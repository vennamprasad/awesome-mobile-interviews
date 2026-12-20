# 🚀 Android Performance Mastery: Senior & Staff Interview Questions

> **Target Audience:** Senior / Staff Android Engineers.
> **Scope:** Memory, UI Rendering & Compose, App Startup, Network & Battery, Profiling & Benchmarking, and Real-World Scenarios.

![Performance](https://img.shields.io/badge/Android-Performance-orange?style=for-the-badge&logo=android)

---

## 📖 Table of Contents
- [Level 1: Memory Management (Q1–Q5)](#level-1-memory-management)
- [Level 2: UI Rendering & Jetpack Compose (Q6–Q12)](#level-2-ui-rendering--jetpack-compose)
- [Level 3: App Startup & Baseline Profiles (Q13–Q16)](#level-3-app-startup--baseline-profiles)
- [Level 4: Network & Battery (Q17–Q20)](#level-4-network--battery)
- [Level 5: Tools, Profiling & Benchmarking (Q21–Q24)](#level-5-tools-profiling--benchmarking)
- [Level 6: Real-World Scenarios (Q25–Q28)](#level-6-real-world-scenarios)

---

## Level 1: Memory Management

### Q1. What is the difference between Dalvik and ART memory models?
**Answer:**
*   **Dalvik (Android 1.0–4.4):** Used Trace JIT and stop-the-world GC pauses that caused noticeable frame drops.
*   **ART (Android 7.0+ Modern Hybrid):** Uses **Hybrid Interpreter + JIT + Profile-Guided AOT (`dex2oat`) + Baseline/Cloud Profiles**, fast Thread-Local Allocation Buffers (TLAB), and **Generational Concurrent Copying (CC) / Concurrent Mark-Compact (CMC)** GC to keep UI pauses sub-millisecond.

### Q2. Explain "Memory Churn".
**Answer:**
Rapidly allocating and deallocating objects in a short loop (e.g., inside `onDraw()`).
*   **Effect**: Triggers frequent GC events.
*   **Result**: CPU spikes, dropped frames (Jank).

### Q3. How does `LeakCanary` work internally?
**Answer:**
1.  `AppWatcher` hooks into `Activity.onDestroy()`, `Fragment.onDestroy()` / `onDestroyView()`, `ViewModel.onCleared()`, and `View.onDetachedFromWindow()` via `WeakReference`.
2.  Waits 5 seconds, then runs GC if needed and checks whether the reference cleared.
3.  If not cleared, marks it as **retained**; once retained count reaches the threshold (**5** in foreground, **1** in background), it dumps the heap (`.hprof`), analyzes it with **Shark**, and surfaces the shortest GC root retention path.

### Q4. WeakReference vs SoftReference vs PhantomReference?
**Answer:**
1.  **Strong**: Normal assignment (`val x = Obj()`). Never collected.
2.  **Soft:** Reclaimed under memory pressure—**avoid for Android caching** (ART reclaims `SoftReference`s aggressively; use `android.util.LruCache` instead).
3.  **Weak**: Collected eagerly on the next GC event. (Good for avoiding leaks in Listeners/Handlers).
4.  **Phantom**: Enqueued after an object becomes phantom-reachable (post-finalization; `get()` always returns `null`). Used with reference queues / `Cleaner` for safe native cleanup instead of deprecated `finalize()`.

### Q5. What is a "Bitmap Pool"?
**Answer:**
Reusing Bitmap memory to avoid allocation cost.
*   **Why**: Bitmaps are large. Allocating them forces OS to find contiguous memory blocks.
*   **How**: Use `BitmapFactory.Options.inBitmap` to recycle an existing bitmap's memory for a new image of the same size.

---

## Level 2: UI Rendering & Jetpack Compose

### Q6. How does Android render a frame? (The Pipeline)
**Answer:**
1.  **Measure**: View determines its size.
2.  **Layout**: View determines its position.
3.  **Draw**: View generates display lists.
4.  **Sync**: CPU sends data to GPU.
5.  **Rasterize**: GPU turns primitives into pixels.
6.  **Composite**: SurfaceFlinger combines layers.

### Q7. What is "Overdraw"? How to debug it?
**Answer:**
Painting the same pixel multiple times in a single frame (e.g., Background color + Card color + Image + Text).
*   **Debug**: "Debug GPU Overdraw" in Developer Options.
    *   **Blue**: 1x
    *   **Green**: 2x
    *   **Pink**: 3x
    *   **Red**: 4x+ (Bad)

### Q8. Why is `ConstraintLayout` better for performance than nested `LinearLayouts`?
**Answer:**
`ConstraintLayout` flattens the view hierarchy.
Nested layouts cause "Exponential Measurement" (Parent triggers measure called on Child, Child triggers measure on Parent). Flat hierarchy = Single pass.

### Q9. What is `Choreographer`?
**Answer:**
The coordinator of the UI loop. It listens to VSYNC signals (hardware refresh). When VSYNC triggers, Choreographer tells the main thread to run `doFrame()` (Input -> Animation -> Traversal).

### Q10. Why should you never block the Main Thread?
**Answer:**
Android targets 60–120 FPS (16.6ms per frame at 60Hz, 8.3ms at 120Hz). If Main Thread work exceeds the VSYNC budget, frames are dropped ("Jank") and blocking for 5+ seconds triggers an ANR.

### Q11. How do you optimize Jetpack Compose recomposition and frame timing?
**Answer:**
- **Defer state reads across phases:** Read rapidly changing scroll/animation state inside `Modifier.offset { ... }` (Layout phase) or `Modifier.graphicsLayer { ... }` (Draw phase) so Composition is skipped.
- **Stable keys & Strong Skipping:** Provide `key` and `contentType` in `LazyColumn`; Kotlin 2.0.20+ enables **Strong Skipping Mode** by default (comparing unstable types with `===` and memoizing lambdas), while `@Immutable` / `ImmutableList` preserves structural `equals()` skipping.
- **Use `derivedStateOf`** when inputs (e.g., scroll offset) change much faster than the derived UI decision (e.g., showing a FAB).

### Q12. What is `RenderThread` and why can a frame drop even when `doFrame()` is fast?
**Answer:**
`doFrame()` prepares display lists on the UI thread, while **`RenderThread`** compiles shaders, uploads textures, and submits GPU commands. Heavy GPU overdraw, large uncached bitmaps, or shader compilation stalls on `RenderThread` can miss VSYNC even with a fast UI thread.

---

## Level 3: App Startup & Baseline Profiles

### Q13. Cold Start vs Warm Start vs Hot Start?
**Answer:**
*   **Cold:** App process is dead. OS creates process -> `Application.onCreate()` -> Activity -> Layout -> First Draw (slowest).
*   **Warm:** Process exists, but Activity needs recreation (e.g., after OS evicted Activity or configuration change).
*   **Hot:** Activity is in memory and simply brought to the foreground (fastest).

### Q14. How to optimize Cold Start time?
**Answer:**
1.  **Lazy / Deferred Init:** Move non-critical SDK setups out of `Application.onCreate()` using `androidx.startup` or background initialization.
2.  **`ViewStub` / Compose Lazy Loading:** Defer inflating off-screen or secondary UI.
3.  **Baseline Profiles:** Pre-compile startup and critical-path methods via AOT at install time.

### Q15. What is a Baseline Profile?
**Answer:**
A list of hot classes and methods (generated via Macrobenchmark `BaselineProfileRule` into `baseline-prof.txt` via the `androidx.baselineprofile` Gradle plugin, then compiled by AGP into a binary ART profile inside the AAB/APK). ART uses it to AOT-compile critical startup and Compose paths **at install time**, cutting cold-start and first-frame JIT jank.

### Q16. How to detect Slow Startup?
**Answer:**
*   **Logcat:** Look for `ActivityTaskManager: Displayed com.example/.MainActivity: +850ms` (on Android 10+; `ActivityManager` on older releases) and call `reportFullyDrawn()` once async content renders.
*   **Jetpack Macrobenchmark & Android Vitals:** Track Time To Initial Display (`TTID`) and Time To Full Display (`TTFD`).

---

## Level 4: Network & Battery

### Q17. How does `JobScheduler` / `WorkManager` save battery?
**Answer:**
They batch deferrable work and respect constraints (`NetworkType.UNMETERED`, charging, idle), preventing repeated cellular radio wakeups ("Radio Active State" tail drain).

### Q18. What is Doze Mode & App Standby?
**Answer:**
When unplugged, stationary, and screen-off, Doze restricts network access, ignores standard wake locks, and defers `JobScheduler`/`WorkManager` jobs until periodic maintenance windows.

### Q19. GZIP vs Brotli?
**Answer:**
Compression algorithms for HTTP responses:
*   **GZIP:** Supported natively by OkHttp out of the box.
*   **Brotli:** Typically achieves higher compression ratios than GZIP; supported in OkHttp by adding the **`okhttp-brotli`** (`BrotliInterceptor`) artifact.

### Q20. Protocol Buffers vs JSON?
**Answer:**
*   **JSON:** Human-readable text; larger wire size and slower reflection/string parsing.
*   **Protobuf:** Compact binary wire format with generated code; ideal for high-throughput telemetry, offline payloads, or Proto DataStore.

---

## Level 5: Tools, Profiling & Benchmarking

### Q21. `Systrace` vs `Perfetto`?
**Answer:**
*   **Systrace:** Legacy Python/HTML trace wrapper.
*   **Perfetto:** Modern standard (`ui.perfetto.dev`) with shared-memory ring buffers, kernel scheduler (`ftrace`) tracks, native heap profiling (`heapprofd`), Compose tracing, and SQLite `trace_processor` queries.

### Q22. What is `StrictMode`?
**Answer:**
A debug-only runtime policy (`ThreadPolicy` for **Disk/Network** on the Main Thread and `VmPolicy` for unclosed `Closeable` / `Activity` leaks):
```kotlin
StrictMode.setThreadPolicy(
    StrictMode.ThreadPolicy.Builder()
        .detectDiskReads()
        .detectDiskWrites()
        .detectNetwork()
        .penaltyLog()
        .build()
)
```

### Q23. Use cases for "Profile HWUI / GPU Rendering" bars?
**Answer:**
Displays per-frame stacked bars relative to the 16.6ms (60Hz) / 8.3ms (120Hz) horizontal threshold: spikes in Measure/Layout indicate nested XML or layout churn; spikes in Sync/Upload or Swap Buffers point to heavy bitmaps or GPU bottlenecks.

### Q24. What is the difference between Jetpack Microbenchmark and Macrobenchmark?
**Answer:**
*   **Microbenchmark:** Measures tight CPU/Kotlin code loops (parsers, algorithms, DB queries) in isolation with warmup/JIT control.
*   **Macrobenchmark:** Drives the full compiled release app (`StartupTimingMetric`, `FrameTimingMetric`) from outside the app process and generates **Baseline Profiles**.

---

## Level 6: Real-World Scenarios

### Q25. User reports App freezes when scrolling a huge list of images.
**Debug:** Likely doing Bitmap decoding on the Main Thread, allocating inside `onBindViewHolder`, or missing downsampling/caching.
**Fix:**
1.  Load images asynchronously with **Coil** or **Glide** sized to the target view.
2.  In Compose, use `LazyColumn` with stable `key` and `contentType`; in `RecyclerView`, share `RecycledViewPool` and use `ListAdapter` (`DiffUtil`).
3.  Inspect allocations and CPU flame charts in Android Studio Profiler / Perfetto.

### Q26. Battery Historian / Perfetto shows a WakeLock held for hours.
**Debug:** App kept the CPU awake preventing deep sleep.
**Fix:** Search for `PowerManager.WakeLock` and wrap `release()` in `finally` (or pass a safety timeout to `acquire(timeoutMs)`), replacing manual wake locks with `WorkManager` wherever possible.

### Q27. App takes 5 seconds to show the first screen on low-end devices.
**Debug:** Heavy synchronous initialization in `Application.onCreate()`, reflection-heavy DI/JSON setup, or missing Baseline Profile.
**Fix:** Use `androidx.startup`, initialize non-critical SDKs lazily/off the main thread, switch reflection processors to KSP/codegen, and ship a Baseline Profile.

### Q28. ANRs happen intermittently in production.
**Debug:** Main thread blocked for >5 seconds (input dispatch) or BroadcastReceiver/Service timeout.
**Fix:**
Inspect Play Console ANR stack traces, **`ApplicationExitInfo`** (`REASON_ANR`), or Perfetto:
*   **Blocked / Waiting:** Lock contention or `synchronized` I/O on main thread (`SharedPreferences.apply()` fsync).
*   **Binder Transaction:** Synchronous IPC to system services or another process (`PackageManager`, `LocationManager`) holding up UI thread.
*   **CPU Starvation:** Heavy computation or GC thrashing delaying Choreographer/input dispatch.
