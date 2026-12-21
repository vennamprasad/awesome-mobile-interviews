# 🛡️ Embrace.io: Mobile-Native Observability & ANR Forensics

> **A guide to mobile-focused telemetry, ANR investigation, session timelines, and native crash context.**

---

## 📌 Executive Summary

Mobile observability products differ in instrumentation, sampling, platform support, and data retention. This guide discusses Embrace's mobile-focused capabilities; verify current collection behavior, SDK configuration, and privacy controls in the vendor documentation before relying on specific coverage claims.

Session-oriented telemetry can provide context such as network events, memory warnings, breadcrumbs, view lifecycles, and UI responsiveness. The available detail depends on instrumentation, product settings, privacy filtering, and platform constraints; it should not be assumed to capture every event or session.

---

## 🏗️ Session Context vs. Event or Crash-Only Telemetry

```
Example Event or Crash-Only Telemetry:
[ User Session ] ──(Sampling / Filtering)──> [ Some Context Omitted ]
[ User Session ] ──(No Captured Event)─────> [ No Event Record ]
[ User Session ] ──(Crash!)────────────────> [ Crash Report ]

Session-Oriented Mobile Telemetry (When Configured):
[ Instrumented Events ] ──(Local Buffer)──> [ Contextual Timeline ]
                                                 │
      ┌──────────────────────────────────────────┴─────────────────────────┐
      │ • View transitions (Compose / SwiftUI)                             │
      │ • Main thread blockages & unresponsiveness (>100ms)                │
      │ • Instrumented request metadata, subject to filtering and privacy  │
      │ • Memory warnings & thermal state throttle events                   │
      │ • Custom breadcrumbs & user interaction taps                       │
      └────────────────────────────────────────────────────────────────────┘
```

### Key Differences in Production

| Dimension | Datadog / New Relic | Firebase Crashlytics | Embrace.io |
| :--- | :--- | :--- | :--- |
| **Session Model** | Sampling and session settings vary by product and plan. | Crash and non-fatal reports; verify current feature scope. | Session context depends on SDK configuration, platform support, and retention settings. |
| **ANR Forensics** | Capabilities depend on SDK and OS support. | Platform diagnostics and configured reports. | Review available thread and ANR context for the target platform and SDK version. |
| **Out-of-Memory (OOM)** | May be inferred from session termination or platform signals. | Review available process-exit and crash data. | Memory and termination context depends on instrumentation and platform signals. |
| **Network Telemetry** | Instrumentation, filtering, and capture policies vary. | Available through configured SDK integrations. | Verify network metadata coverage and privacy filtering in current vendor documentation. |

---

## 🔬 Solving the "Mystery ANR" (Application Not Responding)

In Android, an ANR is triggered when:
1. The app does not respond to an input event (e.g., key press or screen touch) within **5 seconds**.
2. A `BroadcastReceiver` does not finish executing within **10 seconds** (foreground) or **60 seconds** (background).

### Why Standard ANR Reports Fail
Google Play Console and standard crash reporters only take a **single snapshot** of the stack trace at the exact moment the ANR dialog pops up. 
Often, this snapshot shows an innocent method:
```text
"main" prio=5 tid=1 Native
  at android.os.MessageQueue.nativePollOnce(Native Method)
  at android.os.MessageQueue.next(MessageQueue.java:335)
  at android.os.Looper.loop(Looper.java:206)
```
This tells the engineer **nothing** about what locked the main thread for the previous 4.9 seconds!

### How Embrace Solves It: Thread Sampler
Embrace runs a background watchdog that samples the main thread periodically (e.g., every 100ms) whenever the main thread is unresponsive:
1. It records the call tree over time (e.g., Disk I/O on main thread during SharedPreferences read).
2. It detects **Binder IPC deadlocks** where the app was waiting for a system service (e.g., `LocationManager` or `AudioManager`).
3. It visualizes the ANR as an **interactive flame graph** showing the percentage of time spent in each blocking call leading up to the freeze.

---

## 💻 Implementation & Production Setup

### Android (Kotlin) Implementation

```kotlin
// build.gradle.kts
plugins {
    id("io.embrace.swazzler") version "6.0.0"
}

dependencies {
    implementation("io.embrace:embrace-android-sdk:6.0.0")
}
```

```kotlin
// Application class
class MobileApp : Application() {
    override fun onCreate() {
        super.onCreate()
        
        // Initialize Embrace as early as possible in Application.onCreate
        Embrace.getInstance().start(this)
        
        // Set user context
        Embrace.getInstance().setUserIdentifier("user_849204")
        Embrace.getInstance().addUserPersona("prime_subscriber")
        
        // Add custom breadcrumbs
        Embrace.getInstance().addBreadcrumb("Checkout Flow Initiated")
    }
}

// Measuring custom critical user flows via OpenTelemetry Spans & Exceptions (Embrace Android SDK 6+)
class CheckoutViewModel : ViewModel() {
    private var checkoutSpan: EmbraceSpan? = null

    fun startCheckout() {
        checkoutSpan = Embrace.getInstance().startSpan("checkout_latency")
    }

    fun onCheckoutSuccess() {
        checkoutSpan?.addAttribute("payment_type", "google_pay")
        checkoutSpan?.stop()
    }

    fun onCheckoutFailed(error: Throwable) {
        checkoutSpan?.stop(ErrorCode.FAILURE)
        Embrace.getInstance().logException(
            error,
            Severity.ERROR,
            mapOf("step" to "stripe_payment_intent")
        )
    }
}
```

### iOS (Swift) Implementation

```swift
import UIKit
import EmbraceIO

@main
class AppDelegate: UIResponder, UIApplicationDelegate {
    func application(
        _ application: UIApplication,
        didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
    ) -> Bool {
        // Setup and start Embrace Apple SDK 6+ immediately
        do {
            let options = Embrace.Options(appId: "YOUR_APP_ID", platform: .iOS)
            try Embrace.setup(options: options).start()
        } catch {
            print("Failed to start Embrace: \(error)")
        }
        
        return true
    }
}

// Logging custom views and network breadcrumbs
class ProductDetailViewController: UIViewController {
    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        Embrace.client?.add(event: .breadcrumb("ProductDetail_Opened"))
    }
}
```

---

## 📊 Battery & Performance Footprint Optimization

Continuous or high-volume telemetry can affect performance and battery use. How should teams evaluate this trade-off?

1. **Local Buffering**: A ring buffer can keep recent telemetry locally; measure allocation and memory costs on supported devices.
2. **Batch Compression & Upload**: Logs and metrics are compressed via Zstandard (`zstd`) and flushed to disk. They are uploaded:
   - When the app transitions to the background (`onStop` / `didEnterBackground`).
   - At the beginning of the subsequent app launch.
3. **Deferred Uploads**: Where the SDK supports it, defer non-critical uploads until network and app-start constraints allow.

---

## 🎯 Staff / Lead Interview Questions & Scenarios

### Q1: "How do you detect and fix an Out-Of-Memory (OOM) crash when Android's Low Memory Killer (LMK) sends a SIGKILL that bypasses all Java/Kotlin try-catch blocks?"
* **Answer**: The OS LMK terminates processes with `SIGKILL` (signal 9), which cannot be caught by any language-level uncaught exception handler or signal handler.
* **Architecture Solution**:
  1. Record continuous memory state markers (`ActivityManager.getMemoryInfo()`, device available RAM, JVM heap usage, low-memory trim callbacks `onTrimMemory(TRIM_MEMORY_RUNNING_CRITICAL)`) to a small memory-mapped file (`mmap`).
  2. On the next application launch, if the app did not shut down cleanly via normal lifecycle callbacks and the last recorded memory marker indicated critical memory pressure, the session is classified as an **OOM Termination**.
  3. Inspect the session timeline to find high bitmap allocations, retained fragment/activity leaks (e.g., LeakCanary), or unconstrained cache sizes.

### Q2: "Why choose Embrace over Datadog for an enterprise mobile application?"
* **Trade-off Analysis**:
  - Choose **Datadog** if your organization already uses Datadog for backend Kubernetes/APM and demands unified W3C distributed trace correlation from the mobile screen all the way to backend PostgreSQL queries.
  - Consider **Embrace** when mobile-specific context for ANRs, cold starts, memory pressure, and session freezes is a priority; compare collection behavior, SDK overhead, data controls, and pricing with alternatives.
