# 💜 Kotlin Mastery for Android & Mobile Engineers

> **A practical curriculum for Kotlin: Language Internals, Advanced Coroutines, Reactive Asynchronous Flows, and Interview Coding Patterns.**

![Kotlin](https://img.shields.io/badge/Language-Kotlin-7F52FF?style=for-the-badge&logo=kotlin)
![Coroutines](https://img.shields.io/badge/Concurrency-Coroutines-blue?style=for-the-badge)
![Flows](https://img.shields.io/badge/Reactive-Flows_&_Channels-green?style=for-the-badge)

Examples target Kotlin/JVM 1.9+ on Android. Treat each example as a separate excerpt unless it explicitly builds on another. Imports, app models, layouts and repository implementations may be omitted. Test excerpts assume the indicated test libraries and fixtures.
---

## 📖 Module Catalog

| Submodule | Description | Link |
| :--- | :--- | :--- |
| **01. Language Fundamentals** | 10-chapter deep-dive into language fundamentals, OOP, null safety, lambdas, collections, generics, delegation, and modern best practices. | **[01. Language Fundamentals](./01_language_fundamentals/README.md)** |
| **02. Coroutines Concurrency** | 10-part master guide covering structured concurrency, scopes (`viewModelScope`, `lifecycleScope`), dispatchers, cancellation, error handling, mutex, and testing. | **[02. Coroutines](./02_coroutines/README.md)** |
| **03. Flows & Channels** | 11-part reactive streaming guide covering Cold vs Hot flows, `StateFlow` vs `SharedFlow`, debounce search, pagination, offline-first sync, and testing with Turbine. | **[03. Flows & Channels](./03_flows_and_channels/README.md)** |
| **04. Kotlin Cheat Sheet** | Quick-reference syntax guide for data types, null safety, collections, functions, scope functions, classes, and visibility modifiers. | **[04_cheatsheet.md](./04_cheatsheet.md)** |
| **05. Coding Challenges** | Practical interview coding questions and algorithm implementations written in idiomatic Kotlin. | **[05_coding_challenges.md](./05_coding_challenges.md)** |

---

## ⚡ High-Yield Kotlin Interview Topics

1. **Inline Functions & `reified` Type Parameters:** Inlining can avoid some lambda allocations. A reified parameter enables runtime checks of the outer type, but `List<String>` and `List<Int>` still erase to the same JVM class.
2. **Structured Concurrency:** Why coroutines launched in child scopes cancel when parent scopes fail, and how `SupervisorJob` isolates child failures.
3. **StateFlow vs SharedFlow vs Channel:**
   - `StateFlow`: Hot, holds single latest state, `replay = 1`, conflated (suppresses structurally equal emissions via `equals`), lifecycle-safe with `repeatOnLifecycle` / `collectAsStateWithLifecycle`.
   - `SharedFlow`: Hot, multicast broadcast stream with configurable `replay` and `extraBufferCapacity` (drops events if `replay = 0` and no collectors are active).
   - `Channel`: Hot, queue-based, 1-to-1 point-to-point consumer pattern (each buffered item is received by at most one consumer).
4. **Value Classes (`@JvmInline value class`):** Domain-specific type safety that can be unboxed or optimized by the Kotlin compiler; some use cases require boxing.
