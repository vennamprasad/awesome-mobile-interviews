# 🚀 Level 4: Large-Scale Mobile System Design (Instagram Stories & High-Frequency Stock Ticker)

> **Architecting large-scale mobile client systems: video pre-warming for short-form feeds, and high-frequency streaming engines with binary protocols and conflated UI rendering.**

---

## 📌 Executive Summary & Interview Framing

Level 4 system design questions push mobile candidates beyond standard CRUD operations. These questions test an architect's ability to handle **heavy multimedia streaming pipelines, hardware limitations, network congestion, and high-throughput thread concurrency**.

We analyze two classic large-scale system design problems asked at Meta, Netflix, Robinhood, and Citadel:
1. **Scenario A: Instagram Stories & TikTok Feed (Heavy Media, Transient, Fast Playback)**.
2. **Scenario B: High-Frequency Trading / Stock Ticker (10,000 Updates/Second Stream)**.

---

# 📱 Scenario A: Instagram Stories & TikTok Video Feed

## 1. Core Requirements & Performance Targets
- **Fast Playback**: When the user advances, playback should start promptly without a visible buffering delay when the needed segment is preloaded.
- **Bandwidth Discipline**: Do not blindly download full 60-second 4K videos that the user might skip after 1 second.
- **Resumable Uploads**: User video uploads must survive network dropouts and app backgrounding.

---

## 2. Video Streaming Architecture: HLS / DASH & Fragmented MP4

Never stream raw, monolithic `.mp4` video files! Monolithic files force the device to download the entire video header before playback can begin.

```mermaid
flowchart LR
    CDN["Video server / CDN"]
    Manifest["HLS / DASH manifest<br/>Master playlist"]
    C1["Chunk 1<br/>Prefetch candidate"]
    C2["Chunk 2<br/>Stream during playback"]
    C3["Chunk 3<br/>Adaptive bitrate"]
    CDN --> Manifest
    Manifest --> C1
    Manifest --> C2
    Manifest --> C3
```

- **Chunked Segments**: Videos are segmented into short chunks (typically **2–6 seconds**; ~2 seconds for low-latency short-form feeds) using **MPEG-TS (`.ts`) for HLS** or **fragmented `.mp4` (`fMP4` / `.m4s`) for DASH and CMAF HLS**.
- **Adaptive Bitrate Streaming (ABR)**: The client dynamically switches between 480p, 720p, and 1080p based on measured network bandwidth and dropped frame rate.

---

## 3. The ExoPlayer Dual-Player Pre-Warming Engine

To achieve instant playback when advancing through stories, production apps maintain a **Dual-Player Pool**:

```mermaid
flowchart TD
    Watch["User watching Story A"]
    Active["Active ExoPlayer"]
    Standby["Standby ExoPlayer"]
    Next["Story B preload"]
    Swap["Swap player when selected segment is buffered"]
    Reset["Reset former active player for Story C"]
    Watch --> Active
    Active --> Standby
    Standby --> Next
    Next --> Swap
    Swap --> Reset
```

### Pre-Fetching Algorithm:
1. Download a bounded, selected portion of the next stories into a media cache configured for the app's device and storage targets (on modern Media3, `DefaultPreloadManager` and `PreloadMediaSource` can manage ranked preloading alongside a cache).
2. If the user watches past second 1 of Story A, begin streaming Chunk 2 and Chunk 3 of Story A.
3. If the user skips immediately, stop unnecessary downloads of the remaining chunks so bandwidth is used on content the user actually watches.
4. Keep the active/standby decoder pool small (typically 2 `ExoPlayer` instances) because Android devices enforce hardware `MediaCodec` instance limits; creating too many initialized players risks codec exhaustion errors.

---

## 4. Resumable Chunked Video Uploads

Uploading a 50 MB video fails frequently on poor cellular connections.

```kotlin
class ResumableVideoUploader(
    private val api: MediaApi,
    private val db: UploadDatabase
) {
    suspend fun uploadVideo(file: File, uploadId: String) = withContext(Dispatchers.IO) {
        val chunkSize = 2 * 1024 * 1024 // 2 MB chunks
        val totalBytes = file.length()
        val totalChunks = (totalBytes + chunkSize - 1) / chunkSize

        var uploadedChunks = db.uploadDao().getCompletedChunkIndices(uploadId)

        file.inputStream().use { stream ->
            val buffer = ByteArray(chunkSize)
            for (chunkIndex in 0 until totalChunks) {
                if (chunkIndex in uploadedChunks) {
                    var remainingToSkip = chunkSize.toLong()
                    while (remainingToSkip > 0) {
                        val skipped = stream.skip(remainingToSkip)
                        if (skipped <= 0) {
                            val readByte = stream.read()
                            if (readByte == -1) break
                            remainingToSkip -= 1
                        } else {
                            remainingToSkip -= skipped
                        }
                    }
                    continue
                }

                // Read a complete chunk (single InputStream.read() is not guaranteed to fill buffer)
                var totalRead = 0
                while (totalRead < buffer.size) {
                    val readNow = stream.read(buffer, totalRead, buffer.size - totalRead)
                    if (readNow == -1) break
                    totalRead += readNow
                }
                if (totalRead == 0) break
                val chunkData = buffer.copyOf(totalRead)
                val sha256 = MessageDigest.getInstance("SHA-256")
                    .digest(chunkData)
                    .joinToString("") { "%02x".format(it) } // or @OptIn(ExperimentalStdlibApi::class) toHexString()

                val response = api.uploadChunk(
                    uploadId = uploadId,
                    chunkIndex = chunkIndex,
                    totalChunks = totalChunks,
                    checksum = sha256,
                    body = chunkData.toRequestBody()
                )

                if (response.isSuccessful) {
                    db.uploadDao().markChunkCompleted(uploadId, chunkIndex)
                } else {
                    throw IOException("Chunk upload failed. Auto-retry via WorkManager.")
                }
            }
        }
    }
}
```

---

# 📈 Scenario B: High-Frequency Stock Ticker (10,000 Updates/Sec)

## 1. The Bottleneck: UI Thread Starvation

In financial trading apps (Robinhood, Coinbase, Binance), market feeds can emit **10,000 tick updates per second** during market volatility:
- Frame-rate perception varies by device, content, motion, and observer. 60 fps represents about 16.7 ms per frame; 120 fps represents about 8.3 ms per frame.
- Dispatching 10,000 state changes to the UI thread can overload composition and frame processing. Conflate or batch updates before crossing the UI boundary.

---

## 2. The Solution: Conflation & Frame-Rate Decoupling

```mermaid
flowchart TD
    WS["WebSocket tick stream"]
    Ring["In-memory ring buffer"]
    Compute["Compute latest price, volume, and delta"]
    Conflate["Conflate or sample at a display-appropriate rate"]
    UI["Compose UI"]
    WS -->|"Offload parsing"| Ring
    Ring --> Compute
    Compute --> Conflate
    Conflate -->|"Dispatch to main thread"| UI
```

### Kotlin Conflation Implementation:

```kotlin
data class TickerUpdate(val symbol: String, val price: Double, val timestamp: Long)

class MarketDataEngine(private val socketClient: ResilientWebSocketClient) {

    // 1. High-frequency raw binary stream (via OkHttp WebSocketListener ByteString callback)
    private val rawTickFlow: Flow<TickerUpdate> = socketClient.events
        .filterIsInstance<SocketEvent.BinaryReceived>()
        .map { parseProtobufTicker(it.payload) } // Decode binary ByteString payload

    // 2. Mutate state in place and only copy a snapshot after sampling at ~60 Hz
    private val latestPrices = ConcurrentHashMap<String, TickerUpdate>()

    // sample(16.milliseconds) limits emissions to at most one per 16 ms window,
    // avoiding ConcurrentHashMap.toMap() allocations on every incoming tick
    @OptIn(FlowPreview::class)
    val uiStateFlow: Flow<Map<String, TickerUpdate>> = rawTickFlow
        .onEach { update -> latestPrices[update.symbol] = update }
        .sample(16.milliseconds)
        .map { latestPrices.toMap() }
        .flowOn(Dispatchers.Default)
}
```

---

## 3. Protocol Efficiency: Protobuf / FlatBuffers vs. JSON

Parsing high-volume JSON data can create significant transient allocations. The exact GC impact depends on payload shape, parser implementation, object lifetime, and device heap.

### FlatBuffers: Direct-Access Serialization
- **Protocol Buffers (Protobuf)**: Uses compact binary encoding and generated types. Size and CPU gains vary by fields and tooling.
- **FlatBuffers**: Reads selected fields from the binary buffer through direct access APIs, supporting low-allocation read patterns.
- Accessing a stock price is format and implementation dependent:
  $$\text{Price} = \text{ByteBuffer.getDouble(offset + 8)}$$
  **Allocation cost depends on the API and access path; direct scalar access can avoid intermediate objects.**

---

## 🎯 Staff / Lead Interview Questions & Scenarios

### Q1: "In Instagram Stories, how do you handle cache eviction so the app doesn't consume 10 GB of phone storage after a week of browsing?"
* **Answer**:
  - Implement a **Two-Tier Eviction Policy**:
    1. **Time-To-Live (TTL)**: Stories are transient and expire after 24 hours. The local media index periodically deletes any cached chunks older than 24 hours.
    2. **Bounded Least Recently Used (LRU) Disk Cache**: Configure ExoPlayer's cache with a device-appropriate byte limit and an eviction policy. When the limit is reached, media chunks should be purged according to use and policy, subject to storage and process constraints.

### Q2: "In a real-time trading app, what is the 'Ghost Tick' problem, and how do you prevent displaying stale prices?"
* **Answer**:
  - **The Problem**: Network packets can arrive out of order over mobile networks, or an old packet buffered in the OS socket queue might be delivered after a newer trade has already occurred.
  - **The Solution**: Every tick payload must include a **Monotonic Server Timestamp / Sequence ID**.
    The mobile client maintains a `lastKnownTimestamp` per ticker symbol. If an incoming packet has $\text{timestamp} \le \text{lastKnownTimestamp}$, it is discarded immediately as an outdated "Ghost Tick."
