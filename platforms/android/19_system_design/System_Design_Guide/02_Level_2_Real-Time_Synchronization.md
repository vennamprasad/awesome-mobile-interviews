# ⚡ Level 2: Real-Time Mobile Synchronization & Messaging Protocols

> **Architecting low-latency, battery-aware real-time systems: WebSocket connection lifecycles, half-open TCP detection, monotonic gap reconciliation, delivery receipts, and hybrid FCM fallback.**

---

## 📌 Executive Summary & Interview Framing

Designing a real-time mobile system (e.g., WhatsApp, Slack, Uber Driver Location, Robinhood Stock Ticker) tests an engineer's understanding of **networking protocols, battery conservation, and distributed state consistency**.

In production mobile environments, connections are notoriously unstable:
- Devices constantly switch between Wi-Fi and 5G cellular towers.
- Devices enter subway tunnels (dead zones) or airplane mode.
- Operating systems (Android Doze Mode and iOS Background Execution limits) aggressively freeze CPU background threads and terminate open sockets to preserve battery.

A well-designed real-time architecture should handle abrupt disconnects, half-open TCP states, message ordering, and hybrid push notification wake-ups.

---

## 🌐 Protocol Selection Matrix for Mobile

| Protocol | Latency | Battery Overhead | Server -> Client | Client -> Server | Mobile Fit & Use Cases |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Short Polling** | High (5–30s) | High (Frequent radio wakeups) | Pulled | Pulled | ⚠️ Usually poor for mobile battery use. |
| **Long Polling** | Medium (1–3s) | High (Holds HTTP threads) | Pushed on event | Request-based | ⚠️ Legacy web fallback; avoid on modern mobile apps. |
| **Server-Sent Events (SSE)** | Low (<200ms) | Low (Single persistent HTTP/2 stream) | Yes (Streaming) | No (Unidirectional) | ✅ **Excellent for read-heavy feeds** (LaunchDarkly flags, Live Scores, Stock feeds). |
| **WebSockets** | Low, when the connection is healthy | Medium (Requires heartbeat keepalives) | **Bi-directional** | **Bi-directional** | ✅ **Common for interactive chat and gaming**. |
| **gRPC Streaming** | Low when healthy | Low (Protobuf binary framing over HTTP/2) | **Bi-directional** | **Bi-directional** | ✅ **Enterprise Microservices** |
| **FCM / APNs (Push)** | Variable; delivery is not real-time guaranteed | OS-managed daemon, with platform and configuration limits | Push Wakeup | None | ✅ **Background Notifications & wake-ups**. |

---

## 🏗️ The Hybrid Real-Time Architecture (WebSocket + FCM)

```mermaid
flowchart TD
    Foreground["Foreground state"]
    WebSocket["Active WebSocket"]
    Background["App backgrounded / screen locked"]
    Disconnect["Disconnect active socket"]
    Push["FCM / APNs"]
    Wake["Push wake-up"]
    Store["Persist payload in SQLite"]
    Notify["Post system notification"]
    Foreground --> WebSocket
    WebSocket -->|"Low-latency while healthy"| Foreground
    Foreground -->|"User backgrounds app"| Background
    Background --> Disconnect
    Disconnect --> Push
    Push -->|"Incoming message"| Wake
    Wake --> Store
    Store --> Notify
```

---

## 🔌 Robust WebSocket Connection Lifecycle Management

A naive WebSocket client reconnects in an infinite loop when the internet drops. This creates a **"Thundering Herd"** problem that crashes backend servers when thousands of mobile clients reconnect simultaneously after an outage.

### Production Reconnection Engine:
1. **Exponential Backoff with Full Jitter**:
   $$\text{Delay} = \text{random}(0, \min(\text{MaxDelay}, \text{BaseDelay} \times 2^{\text{attempt}}))$$
2. **Network Callback Integration**: Do not attempt reconnects if Android `ConnectivityManager` indicates `NetworkCapabilities.NET_CAPABILITY_INTERNET` is absent.
3. **Heartbeat / Ping-Pong (Half-Open TCP Detection)**:
   - When a mobile device enters an elevator, the cellular radio often drops without sending a TCP `FIN` or `RST` packet.
   - The phone thinks the socket is still open, but packets are routed into a black hole.
   - **Solution**: Configure OkHttp's `pingInterval(30, TimeUnit.SECONDS)` (OkHttp sends a ping every 30s and expects a pong within that configured interval before failing the socket with `onFailure`; stricter per-ping timeouts like 5 seconds require custom application-level ping/pong tracking).

---

## 💻 Production WebSocket Client (Kotlin Flow)

```kotlin
sealed class SocketEvent {
    object Connected : SocketEvent()
    data class MessageReceived(val payload: String) : SocketEvent()
    data class BinaryReceived(val payload: ByteString) : SocketEvent()
    data class ConnectionError(val throwable: Throwable) : SocketEvent()
    object Disconnected : SocketEvent()
}

// Configure heartbeat on the injected client:
// OkHttpClient.Builder().pingInterval(30, TimeUnit.SECONDS).build()
class ResilientWebSocketClient(
    private val client: OkHttpClient,
    private val request: Request,
    private val reconnectScope: CoroutineScope
) {
    private val socketLock = Any()
    private var webSocket: WebSocket? = null
    private var reconnectJob: Job? = null
    @Volatile
    private var isManuallyDisconnected = false
    private val _events = MutableSharedFlow<SocketEvent>(
        replay = 0,
        extraBufferCapacity = 64,
        onBufferOverflow = BufferOverflow.DROP_OLDEST
    )
    val events: SharedFlow<SocketEvent> = _events.asSharedFlow()

    private val reconnectAttempt = AtomicInteger(0)
    private val maxDelayMs = 30_000L
    private val baseDelayMs = 1_000L

    fun connect() {
        synchronized(socketLock) {
            isManuallyDisconnected = false
            openSocketLocked()
        }
    }

    private fun openSocketLocked() {
        if (isManuallyDisconnected || webSocket != null) return
        val listener = object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                val shouldClose = synchronized(socketLock) {
                    if (isManuallyDisconnected || this@ResilientWebSocketClient.webSocket !== webSocket) {
                        true
                    } else {
                        reconnectAttempt.set(0)
                        false
                    }
                }
                if (shouldClose) {
                    webSocket.close(1000, "Stale or disconnected client")
                    return
                }
                _events.tryEmit(SocketEvent.Connected)
            }

            override fun onMessage(webSocket: WebSocket, text: String) {
                _events.tryEmit(SocketEvent.MessageReceived(text))
            }

            override fun onMessage(webSocket: WebSocket, bytes: ByteString) {
                _events.tryEmit(SocketEvent.BinaryReceived(bytes))
            }

            override fun onClosing(webSocket: WebSocket, code: Int, reason: String) {
                webSocket.close(1000, null)
                val shouldReconnect = synchronized(socketLock) {
                    if (this@ResilientWebSocketClient.webSocket === webSocket) {
                        this@ResilientWebSocketClient.webSocket = null
                        !isManuallyDisconnected
                    } else {
                        false
                    }
                }
                _events.tryEmit(SocketEvent.Disconnected)
                if (shouldReconnect) scheduleReconnect()
            }

            override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
                val shouldReconnect = synchronized(socketLock) {
                    if (this@ResilientWebSocketClient.webSocket === webSocket) {
                        this@ResilientWebSocketClient.webSocket = null
                        !isManuallyDisconnected
                    } else {
                        false
                    }
                }
                _events.tryEmit(SocketEvent.ConnectionError(t))
                if (shouldReconnect) scheduleReconnect()
            }
        }
        webSocket = client.newWebSocket(request, listener)
    }

    private fun scheduleReconnect() {
        if (isManuallyDisconnected) return
        val attempt = reconnectAttempt.getAndIncrement()
        val delayMs = calculateExponentialBackoffWithJitter(attempt)
        synchronized(socketLock) {
            if (isManuallyDisconnected) return
            reconnectJob?.cancel()
            reconnectJob = reconnectScope.launch {
                delay(delayMs)
                synchronized(socketLock) { openSocketLocked() }
            }
        }
    }

    private fun calculateExponentialBackoffWithJitter(attempt: Int): Long {
        val exp = min(maxDelayMs, baseDelayMs * (1L shl min(attempt, 10)))
        return Random.nextLong(0, exp)
    }

    fun sendMessage(text: String): Boolean {
        return synchronized(socketLock) { webSocket }?.send(text) ?: false
    }

    fun disconnect() {
        val activeSocket = synchronized(socketLock) {
            isManuallyDisconnected = true
            reconnectJob?.cancel()
            reconnectJob = null
            webSocket.also { webSocket = null }
        }
        activeSocket?.close(1000, "Normal closure")
    }
}
```

---

## 📬 The 4-Stage Delivery Receipt Protocol (WhatsApp Model)

A robust chat app provides real-time feedback on message states across devices:

```mermaid
sequenceDiagram
    actor Sender
    participant Gateway as Chat Gateway
    actor Recipient
    Sender->>Gateway: 1. Send message
    Gateway-->>Sender: 2. Server ACK
    Gateway->>Recipient: 3. Deliver message
    Recipient-->>Gateway: 4. Delivery receipt
    Gateway-->>Sender: 4. Delivery receipt
    Recipient->>Recipient: 5. User opens conversation
    Recipient-->>Gateway: 6. Read receipt
    Gateway-->>Sender: 6. Read receipt
```

### Monotonic Sequence Numbers & Gap Detection
To detect and recover missing messages when reconnecting:
1. Every message in a conversation has a strictly increasing sequence ID: `seq_id = 101, 102, 103...`.
2. When the app reconnects to the WebSocket, it transmits its latest local sequence:
   ```json
   { "action": "SYNC", "conversation_id": "c_901", "last_seq_id": 102 }
   ```
3. If the server is currently on `seq_id = 107`, it delivers the **delta gap** (messages 103 through 107) in a single compressed batch.

---

## 🎯 Staff / Lead Interview Questions & Scenarios

### Q1: "How do you handle end-to-end encryption (E2EE) key exchange on mobile when a recipient is currently offline?"
* **Answer**:
  - Use the **Signal Protocol (Extended Triple Diffie-Hellman / X3DH) with the Double Ratchet Algorithm**:
    1. During registration, each user publishes a bundle of public keys to the server: an Identity Key, a Signed Pre-key, and a pool of **One-Time Pre-keys**.
    2. When Sender wants to message an offline recipient, the sender asks the server for the recipient’s public Pre-key bundle.
    3. The sender performs a Diffie-Hellman ratchet locally, derives the shared secret session key, and encrypts the message.
    4. The encrypted ciphertext is stored by the server or a relay until the recipient reconnects. The server should not have access to the private session keys.

### Q2: "How do you prevent UI stutter or memory bloat when a chat room receives hundreds of messages per second?"
* **Answer**:
  1. **Batching Database Inserts**: Buffer incoming WebSocket frames in memory for 100ms and write them to SQLite in a single transaction (`db.withTransaction { insertAll(batch) }`), avoiding continuous disk I/O thrashing.
  2. **Diffing & List Slot Reuse**: Use `DiffUtil` (`ListAdapter`) in `RecyclerView` or stable keys (`items(messages, key = { it.id })`) in Jetpack Compose `LazyColumn` so only changed/new items bind or recompose instead of re-rendering the entire chat history.
  3. **Windowed Memory Cache**: Keep only the most recent 50 messages in the active Compose state. Paginate older messages from SQLite on demand as the user scrolls up.
