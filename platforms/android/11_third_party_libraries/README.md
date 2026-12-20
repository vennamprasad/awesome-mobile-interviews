# 📚 Popular Android Third-Party Libraries

> **Essential open-source networking, image loading, serialization, testing, and debugging libraries standard across modern Android production codebases.**

![Libraries](https://img.shields.io/badge/Android-Libraries-orange?style=for-the-badge&logo=android)
![OpenSource](https://img.shields.io/badge/Ecosystem-Open_Source-blue?style=for-the-badge)

---

## 📖 Chapter Index

- **[Android Libraries Interview Guide](./01_android_libraries_guide.md)**
  - **Networking:**
    - **[Retrofit](https://square.github.io/retrofit/):** REST client interface mapping, Retrofit converters (`converter-kotlinx-serialization`, Moshi, Gson), custom `CallAdapter`s.
    - **[OkHttp](https://square.github.io/okhttp/):** HTTP/2 client, connection pooling, cache control headers, application vs network interceptors, certificate pinning.
  - **Image Loading:**
    - **[Coil (Coil 3)](https://coil-kt.github.io/coil/):** Kotlin-first image loader (`io.coil-kt.coil3`) built on Coroutines, Compose (`AsyncImage`), KMP, and decoupled network backends (`coil-network-okhttp` / `coil-network-ktor3`).
    - **[Glide](https://bumptech.github.io/glide/):** Mature View/Compose image loading with bitmap pooling and disk/memory caching.
  - **JSON Serialization:**
    - **Kotlinx Serialization:** Reflection-free compiler plugin serialization (supports KMP).
    - **Moshi:** Modern JVM JSON library with KSP codegen and streaming support.
  - **Logging & Debugging:**
    - **Timber:** Extensible logging utility preventing debug logs leaking to release builds.
    - **LeakCanary:** Automatic memory leak detection in debug builds.
    - **Android Studio Network Inspector / Chucker:** Built-in IDE HTTP profiling and on-device debug HTTP inspection (`library` / `library-no-op`; note: Meta **Flipper** has been deprecated/archived).

*(For Dependency Injection, see [10. Dependency Injection](../10_dependency_injection/README.md); for Media3/ExoPlayer, see [14. Media & Video Streaming](../14_media_and_streaming/README.md).)*

---

## 💡 Library Selection Decision Matrix

| Task | Recommended Modern Choice | Legacy / Alternative | Trade-off |
| :--- | :--- | :--- | :--- |
| **Networking** | Retrofit + OkHttp | Ktor Client | Ktor is multiplatform (KMP), while Retrofit is Android/JVM optimized. |
| **JSON Parsing** | Kotlinx Serialization | Moshi / Gson | Kotlinx Serialization supports compile-time codegen, null safety, and KMP; Gson relies on reflection and ignores Kotlin non-null/default semantics. |
| **Image Loading** | Coil 3 | Glide / Picasso *(Deprecated)* | Coil 3 is Kotlin/Compose-first with KMP support and explicit network engine artifacts; Square deprecated Picasso with no further Maven Central releases. |
| **Memory Leaks** | LeakCanary | Android Studio Profiler | LeakCanary runs automatically during QA/debug; profilers require manual heap dump analysis. |
