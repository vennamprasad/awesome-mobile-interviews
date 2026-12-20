# 📚 Android Libraries Interview Guide
> **Targeted for Mid–Senior Android Developer Roles**
> **Note:** Knowing library trade-offs, internals, and deprecation status is essential for architectural interviews.

![Android](https://img.shields.io/badge/Platform-Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Libraries](https://img.shields.io/badge/Topic-Libraries-orange?style=for-the-badge)
![Open Source](https://img.shields.io/badge/Type-Open_Source-blue?style=for-the-badge)

---

### [Retrofit](https://square.github.io/retrofit/)
A type-safe HTTP client for Android and JVM that maps REST interfaces to OkHttp calls using `suspend` functions and converters (`converter-kotlinx-serialization` built into Retrofit 2.11+, Moshi, or legacy Gson).
**Interview Q:** How do you handle different error/response types, `suspend` adapters, and custom converters in Retrofit? *(Look for `CallAdapter.Factory`, `Converter.Factory`, and sealed `NetworkResult` wrappers.)*

---

### [OkHttp](https://square.github.io/okhttp/)
An HTTP/1.1 & HTTP/2 client providing connection pooling, transparent GZIP, response caching, `CertificatePinner`, `EventListener`, and `Interceptor`s. Share a single `OkHttpClient` instance across the app (deriving per-call customizations via `client.newBuilder()` so the `ConnectionPool` and `Dispatcher` thread pools are reused), and never enable `HttpLoggingInterceptor.Level.BODY` in release builds (token/PII leakage).
**Interview Q:** Explain how application interceptors differ from network interceptors and when to use each. *(App interceptors run once per logical call before retries/redirects and work with offline cache; Network interceptors run per wire attempt, see final headers/redirects, and don't run on cached short-circuits.)*

---

### [Coil (Coil 3)](https://coil-kt.github.io/coil/)
A Kotlin-first, Coroutine-backed image loader (`io.coil-kt.coil3`) with first-class Jetpack Compose (`AsyncImage`), Kotlin Multiplatform (Android/iOS/Desktop/Web) support, and decoupled HTTP fetchers (`coil-network-okhttp` or `coil-network-ktor3` must be added explicitly for remote URLs alongside a shared `SingletonImageLoader`).
**Interview Q:** How does Coil 3 differ from Coil 2 and Glide, and how do you configure a custom `ImageLoader` with shared memory/disk caches?

---

### [Glide](https://bumptech.github.io/glide/)
A mature image loading and caching library with `BitmapPool` reuse, lifecycle-bound request cancellation, GIF/video frame decoding, and experimental Jetpack Compose integration (`com.github.bumptech.glide:compose`, `@ExperimentalGlideComposeApi`).
**Interview Q:** How do you implement custom transformations and control downsampling (`DownsampleStrategy`) to avoid OOMs in Glide?

---

### [Picasso](https://square.github.io/picasso/) *(Deprecated)*
A classic View-era image loading library officially **deprecated by Square** (with no further Maven Central releases). New Kotlin/Compose projects should use **Coil 3** or **Glide**.
**Interview Q:** Why have modern Android apps migrated from Picasso to Coil or Glide? *(Active maintenance, Coroutine/Compose support, modern memory/bitmap pooling, and KMP/OkHttp integration.)*

---

### [Dagger](https://dagger.dev/) / [Hilt](https://dagger.dev/hilt/)
Compile-time DI frameworks generating dependency graphs via **KSP** (or legacy `kapt`). Hilt adds standard Android lifecycle components (`SingletonComponent`, `ViewModelComponent`) on top of Dagger.
*(See [Dagger 2 Guide](../10_dependency_injection/Dagger/01_dagger.md) and [Hilt Guide](../10_dependency_injection/Hilt/01_hilt.md).)*

---

### [Koin](https://insert-koin.io/)
A Kotlin-first DI library using Kotlin DSL (`inline reified` lambdas with runtime graph resolution / service-locator lookup by default) and optional KSP compile-time verification (`koin-annotations` + `koin-ksp-compiler`), popular in **Kotlin Multiplatform (KMP)** projects.
*(See [Koin Guide](../10_dependency_injection/Koin/01_koin.md).)*

---

### [Kotlinx.coroutines](https://github.com/Kotlin/kotlinx.coroutines)
Official structured concurrency and `Flow` library for Kotlin.
*(See [02. Coroutines](../01_kotlin/02_coroutines/README.md) and [03. Flows & Channels](../01_kotlin/03_flows_and_channels/README.md).)*

---

### [Room](https://developer.android.com/jetpack/androidx/releases/room)
Jetpack SQLite persistence library with compile-time SQL verification, KSP support, reactive `Flow` queries, `@Upsert`, migrations, and Room 2.7+ KMP support.
*(See [Room Database Guide](../09_data_and_persistence/Room/01_room.md).)*

---

### [Kotlinx Serialization](https://github.com/Kotlin/kotlinx.serialization) / [Moshi](https://github.com/square/moshi) / [Gson](https://github.com/google/gson)
- **Kotlinx Serialization:** Compile-time, reflection-free serialization (`@Serializable`), Kotlin null-safety & default-value compliant, KMP-ready.
- **Moshi:** Kotlin-friendly JSON library via KSP codegen (`moshi-kotlin-codegen`).
- **Gson *(Legacy for Kotlin)*:** Reflection-based; can assign `null` to non-nullable Kotlin properties and, when no zero-arg constructor exists, uses `Unsafe` to bypass `init` blocks and default parameter values.

---

### [Timber](https://github.com/JakeWharton/timber)
Lightweight extensible logger on top of `android.util.Log`. Plant `DebugTree` only in debug builds and a custom crash-reporting `Tree` in release builds (filtering PII and `Log.DEBUG`/`VERBOSE`).

---

### [LeakCanary](https://square.github.io/leakcanary/)
Automated debug-build memory leak detector (`Shark` heap analyzer) that watches destroyed Activities, Fragments, Views, and ViewModels (`KeyedWeakReference`) and surfaces exact GC root retention paths.
*(See [LeakCanary Guide](../../../engineering/tools-and-devops/memory-and-leak-detection/01_leakcanary_and_memory_profiling.md).)*

---

### [Chucker](https://github.com/ChuckerTeam/chucker) & Android Studio Network Inspector
In-app debug HTTP(S) inspector (via OkHttp `ChuckerInterceptor` using `debugImplementation` `library` and `releaseImplementation` `library-no-op`; configure `.redactHeaders("Authorization", "Cookie")` so sensitive tokens are not stored in plaintext in QA builds). Pair with **Android Studio App Inspection** *(note: Meta's **Flipper** has been deprecated and archived)*.

---

### [Lottie](https://airbnb.io/lottie/)
Renders After Effects vector animations (`lottie-compose`) natively on Android with dynamic property overrides and hardware caching.

---

### [MockK](https://mockk.io/) / [Mockito](https://site.mockito.org/)
Unit-test mocking frameworks (`MockK` supports Kotlin `suspend` functions, `object`s, and final classes natively; prefer real in-memory **fakes** over heavy mocking whenever feasible).

---

### Compose Testing, Screenshot Testing & [Espresso](https://developer.android.com/training/testing/espresso)
- **Compose UI Tests:** `ComposeTestRule` / `Semantics` tree assertions ([12. Compose Testing](../05_jetpack_compose/12_Testing.md)).
- **JVM / Preview Screenshot Tests:** **Roborazzi** / **Paparazzi** (JVM) / **Compose Preview Screenshot Testing** *(Experimental)*.
- **Espresso / UI Automator:** Classic View hierarchy synchronization (`IdlingResource`) and cross-app system UI testing.

---

### [AndroidX Media3 (ExoPlayer)](https://developer.android.com/media/media3)
Modern Jetpack media playback library (`androidx.media3`) replacing deprecated standalone `com.google.android.exoplayer2`. Supports HLS/DASH, Widevine DRM, `MediaSessionService`, and Compose playback.
*(See [14. Media & Video Streaming](../14_media_and_streaming/01_exoplayer_mastery.md).)*

---

### [Ktor](https://ktor.io/)
Kotlin-native asynchronous HTTP client & server framework powered by Coroutines with pluggable engines (`OkHttp`, `Darwin`, `CIO`), WebSockets, and `ContentNegotiation` for KMP apps.

---

### [SQLDelight](https://github.com/cashapp/sqldelight)
Generates type-safe Kotlin APIs directly from `.sq` SQL schemas and queries, supporting Coroutines/`Flow` and Kotlin Multiplatform (Android, iOS, JVM).

---

### [WorkManager](https://developer.android.com/topic/libraries/architecture/workmanager)
Jetpack library for deferrable, persisted background work (`CoroutineWorker`, constraints, chaining, expedited work) that survives app restarts and device reboots while respecting system constraints (note: user force-stop cancels scheduled work).
*(See [06. Jetpack Architecture Components](../06_jetpack_libraries/01_jetpack_architecture_components.md).)*

---

### Jetpack Compose Core (Replacing Deprecated [Accompanist](https://google.github.io/accompanist/))
> **Deprecation Notice:** Most Accompanist modules (`accompanist-pager`, `accompanist-insets`, `accompanist-systemuicontroller`, `accompanist-navigation-animation`, `accompanist-swiperefresh`) are **deprecated** because their capabilities moved into Jetpack Compose core (`HorizontalPager`, `WindowInsets`, `Activity.enableEdgeToEdge()`, `NavHost` transitions, Material 3 `PullToRefreshBox`). Remaining modules such as `accompanist-permissions` and `accompanist-drawablepainter` are marked **feature-complete** and no longer receive new feature development.
