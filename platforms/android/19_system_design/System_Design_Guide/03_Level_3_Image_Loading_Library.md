# 🖼️ Level 3: Design an Image Loading Library from Scratch (Glide / Coil / Kingfisher)

> **High-performance mobile image loading architecture: Multi-tier caching (L1 RAM LRU, L2 BitmapPool, L3 Disk), preventing OOMs via inSampleSize downsampling, request coalescing, and lifecycle-aware cancellation.**

---

## 📌 Executive Summary & Interview Framing

**"Design an Image Loading Library like Glide, Picasso, Coil, or Kingfisher"** is a quintessential Senior and Staff Mobile System Design question asked by Meta, Google, Uber, and Pinterest.

The problem seems simple on the surface ("download a URL and put it into a View"), but at scale, it presents the most brutal performance traps in mobile development:
1. **Uncompressed Bitmap Memory (OOM Catastrophe)**: A single 12MP smartphone photo (4000 × 3000) takes **~48 MB of RAM** when decoded in `ARGB_8888`. Loading 3 such images in a feed will instantly crash the app with an `OutOfMemoryError`.
2. **Garbage Collection Pressure**: Frequently allocating and discarding large bitmap buffers can increase GC work and contribute to frame drops on constrained devices.
3. **RecyclerView / LazyColumn Recycling Race Conditions**: Fast scrolling recycles views, causing images to flicker and show the wrong avatar on the wrong list row.

---

## 🏗️ End-to-End Pipeline Architecture

```mermaid
flowchart TD
    Request["ImageRequest<br/>URL, target size, lifecycle"]
    Coalesce["Request coalescing<br/>Deduplicate identical URLs"]
    Memory["L1 memory cache"]
    Disk["L3 disk cache"]
    Network["L4 network / CDN"]
    Decode["Downsampler & BitmapPool"]
    DecodeOptions["inJustDecodeBounds<br/>inSampleSize<br/>inBitmap"]
    UI["Target UI dispatcher"]
    Request --> Coalesce
    Coalesce --> Memory
    Memory -->|Hit| UI
    Memory -->|Miss| Disk
    Disk -->|Hit| Decode
    Disk -->|Miss| Network
    Network --> Decode
    Decode --> DecodeOptions
    DecodeOptions --> UI
```

---

## 💾 Multi-Tier Caching Strategy

| Cache Tier | Storage Medium | Lookup Latency | Eviction Policy & Size Budget | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **L1: Memory Cache** | Heap RAM (`LruCache<String, Bitmap>`) | Typically low memory lookup latency | Least Recently Used (LRU), with a heap-aware budget. | Fast display for visible and recently viewed images. |
| **L2: BitmapPool** | Reusable bitmap allocations | No universal allocation latency | Reuses compatible mutable buffers via `BitmapFactory.Options.inBitmap`. | Can reduce allocation and GC pressure when dimensions/configuration match. |
| **L3: Disk Cache** | Flash Storage (`DiskLruCache`) | Disk and device dependent | LRU with a configured storage quota. Keyed by a stable URL-derived identifier. | Persists images across cold restarts without network calls. |
| **L4: Network / CDN** | Remote Edge Server | Network and edge dependent | Controlled by HTTP `Cache-Control` / `ETag`. | Source for new or updated media assets. |

---

## 🔬 Preventing OOMs: Mathematical Downsampling & BitmapPool

### 1. Downsampling with `inJustDecodeBounds`
For a 200×200 target, choose a sample factor that reduces memory use while preserving enough detail. The result can still exceed the target, especially for extreme aspect ratios. This Kotlin excerpt uses Android SDK types and a provider that opens a fresh stream on each call.

```kotlin
fun decodeSampledBitmapFromStream(
    inputStreamProvider: () -> InputStream,
    reqWidth: Int,
    reqHeight: Int
): Bitmap {
    require(reqWidth > 0 && reqHeight > 0)
    val options = BitmapFactory.Options().apply {
        // Step 1: Read image dimensions ONLY without allocating pixel memory in RAM
        inJustDecodeBounds = true
    }
    
    inputStreamProvider().use { BitmapFactory.decodeStream(it, null, options) }

    if (options.outWidth <= 0 || options.outHeight <= 0) {
        throw IOException("Cannot read image bounds")
    }
    // Step 2: Compute a power-of-two sample factor.
    options.inSampleSize = calculateInSampleSize(options.outWidth, options.outHeight, reqWidth, reqHeight)

    // Step 3: Enable inJustDecodeBounds = false to actually decode pixels
    options.inJustDecodeBounds = false

    return inputStreamProvider().use { BitmapFactory.decodeStream(it, null, options) }
        ?: throw IOException("Cannot decode bitmap")
}

private fun calculateInSampleSize(rawWidth: Int, rawHeight: Int, reqWidth: Int, reqHeight: Int): Int {
    var inSampleSize = 1
    if (rawHeight > reqHeight || rawWidth > reqWidth) {
        val halfHeight = rawHeight / 2
        val halfWidth = rawWidth / 2
        while ((halfHeight / inSampleSize) >= reqHeight && (halfWidth / inSampleSize) >= reqWidth) {
            inSampleSize *= 2
        }
    }
    return inSampleSize
}
```

### 2. Memory Recycling with `BitmapPool` & `inBitmap`
In older or poorly pooled implementations, scrolling through large images can repeatedly allocate bitmap memory. This may increase GC pressure and contribute to frame drops on constrained devices.

Using `inBitmap`:
- Optionally set `inBitmap` to an exclusively owned mutable candidate. From API 19 the decoded pixels must fit its allocation. Earlier versions impose additional format and size restrictions.
- Always use the returned bitmap. If reuse fails with `IllegalArgumentException`, release the candidate according to pool ownership rules and retry once with a fresh stream and no `inBitmap`.

---

## ⚡ Request Coalescing (Deduplication)

If a user opens a screen containing a grid where 5 image views display the same creator avatar (`avatar_90.jpg`), a naive library makes 5 identical network calls.

### The Solution: Shared Deferred Jobs
Use a lifecycle-owned scope with a `SupervisorJob` and cancel it on shutdown. This Android API 24+ excerpt assumes each URL uniquely identifies the result. Include transformations, size and user identity in the key if they affect the response.
```kotlin
class RequestCoalescer(
    private val scope: CoroutineScope
) {
    private val inFlightRequests = ConcurrentHashMap<String, Deferred<Bitmap>>()

    suspend fun load(url: String, fetcher: suspend () -> Bitmap): Bitmap {
        val candidate = scope.async(Dispatchers.IO, start = CoroutineStart.LAZY) { fetcher() }
        val existing = inFlightRequests.putIfAbsent(url, candidate)
        val deferred = if (existing == null) {
            candidate.invokeOnCompletion { inFlightRequests.remove(url, candidate) }
            candidate.start()
            candidate
        } else {
            candidate.cancel()
            existing
        }
        return deferred.await()
    }
}
```
Overlapping callers can await one request. Each active caller resumes independently. Cancelling a waiter leaves the shared producer running in its owning scope.

---

## 🛑 Lifecycle-Aware Cancellation & Fast Scrolling

When a user rapidly flings through a list of 100 items:
- Items 1 to 20 enter and leave the screen in **less than 500 milliseconds**.
- If network requests for items 1 to 20 continue downloading, they congest the network queue and delay item 21 (which the user is actually looking at!).

### Implementation:
1. Bind the loading Coroutine job to the view's lifecycle:
   ```kotlin
   // In Compose:
   @Composable
   fun AsyncImage(url: String, contentDescription: String?) {
       var bitmap by remember(url) { mutableStateOf<Bitmap?>(null) }
       
       // LaunchedEffect automatically cancels the coroutine when this composable leaves composition!
       LaunchedEffect(url) {
           bitmap = try {
               ImageLoader.load(url) // Illustrative loader reports decode and network errors as IOException.
           } catch (error: IOException) {
               null // Render a placeholder or retry affordance in production.
           }
       }
       
       bitmap?.let { Image(bitmap = it.asImageBitmap(), contentDescription = contentDescription) }
   }
   ```
2. For an exclusive request, propagate cancellation to the HTTP call and close its response body. For a shared request, let the producer own cleanup. Cancelling when the last waiter leaves requires additional synchronized subscriber tracking.

---

## 🎯 Staff / Lead Interview Questions & Scenarios

### Q1: "What is `Bitmap.Config.HARDWARE` on Android, and what are its performance tradeoffs?"
* **Answer**:
  - Since API 26, `Bitmap.Config.HARDWARE` stores pixels in graphics memory and is optimized for display. The bitmap object and graphics allocation still consume memory. Profile allocation pressure and rendering on target devices.
  - **Disadvantages**:
    - Immutable (cannot be edited or drawn onto via `Canvas` on the CPU).
    - Cannot be recycled into a standard `BitmapPool` via `inBitmap`.

### Q2: "How do you avoid thread starvation in an image loading library?"
* **Answer**:
  - Avoid using a single global thread pool for every decoding, disk, and network task.
  - **Segregate Dispatchers by I/O and CPU profiles**:
    1. **Network Dispatcher**: Dedicated thread pool of 4 to 8 threads (I/O bound).
    2. **Disk Cache Dispatcher**: Dedicated thread pool of 2 threads (Disk bound; prevents disk I/O contention and flash storage queue saturation).
    3. **Decoding Dispatcher**: Dedicated thread pool sized to `Runtime.getRuntime().availableProcessors()` (CPU bound).
