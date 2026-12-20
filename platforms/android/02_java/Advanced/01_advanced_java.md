# ☕ Advanced Java, JVM Internals & Android Runtime (ART)
> **Targeted for Senior / Staff Android Engineer Roles**
> **Note:** Covers the Java Memory Model, concurrency executors, generics erasure, ClassLoaders, Java–Kotlin interop, and how Android's ART/DEX runtime differs from a standard desktop JVM.

![Java](https://img.shields.io/badge/Language-Java-ED8B00?style=for-the-badge&logo=java&logoColor=white)
![Advanced](https://img.shields.io/badge/Level-Advanced-red?style=for-the-badge)
![Concurrency](https://img.shields.io/badge/Topic-Concurrency_&_ART-blue?style=for-the-badge)

---

## 📖 Table of Contents
- [1. Java Memory Model (JMM) & References](#1-java-memory-model-jmm--references)
- [2. Concurrency, Thread Pools & Synchronization](#2-concurrency-thread-pools--synchronization)
- [3. Generics, Type Erasure & Reflection](#3-generics-type-erasure--reflection)
- [4. ClassLoaders, JVM vs ART, DEX & Desugaring](#4-classloaders-jvm-vs-art-dex--desugaring)
- [5. Java & Kotlin Interoperability](#5-java--kotlin-interoperability)
- [6. Practical Android Interview Scenarios](#6-practical-android-interview-scenarios)

*(For syntax, Big-O tables, `final`/`static`, `==` vs `.equals()`, Streams, and Double-Checked Locking Singleton basics, see [Core Java Cheat Sheet](../Core/02_cheatsheet.md).)*

---

## 1. Java Memory Model (JMM) & References

### Atomicity, Visibility & Ordering (`happens-before`)
The Java Memory Model defines the rules governing how threads observe writes to shared memory across CPU cores and compiler/CPU instruction reorderings:
- **Atomicity:** Operations that complete indivisibly (e.g., reading/writing an `int` or object reference is atomic; `count++` is read-modify-write and **not** atomic).
- **Visibility and ordering** follow the Java Memory Model. A write to a volatile field happens-before every subsequent read of that field in synchronization order. Use `AtomicInteger` or synchronization for compound operations such as increment.

### `WeakReference` vs `SoftReference` vs `PhantomReference`
- **Strong Reference:** Never collected while reachable from a GC Root.
- A `WeakReference` is cleared when the collector determines its target is weakly reachable. Keep a strong reference elsewhere for as long as a listener is required.
- A `SoftReference` may be cleared at the collector’s discretion in response to memory demand. For predictable cache limits, `android.util.LruCache` holds strong references and counts entries by default. Override `sizeOf` to measure bytes.
- A `PhantomReference` registered with a queue enables notification when the collector determines phantom reachability. `get()` always returns `null`. Use explicit cleanup for resources that must be released promptly.

---

## 2. Concurrency, Thread Pools & Synchronization

### `volatile` vs `synchronized` vs `ReentrantLock` / Atomics
- **`volatile`** provides visibility and ordering for individual accesses. It does not provide mutual exclusion.
- **`synchronized`:** Mutual exclusion + visibility + ordering via intrinsic object monitors; reentrant.
- **`ReentrantLock`** supports `tryLock(long timeout, TimeUnit unit)`, optional fairness, interruptible locking and multiple condition queues.
- **`AtomicInteger` and `AtomicReference`** support atomic updates of one variable, including `compareAndSet`. Implementation details depend on the platform.
- **Coordination Primitives:** `CountDownLatch` (one-shot barrier), `CyclicBarrier` (reusable barrier), `Semaphore` (bounding concurrent access permits).

### `ThreadPoolExecutor` Internals (vs `Thread` & `Executors`)
- Starting a dedicated platform thread per task adds scheduling and stack costs. A pool reuses workers.
- `ThreadPoolExecutor(corePoolSize, maximumPoolSize, keepAliveTime, unit, workQueue, handler)` manages worker reuse:
  1. While running with fewer than `corePoolSize` workers, the pool tries to start a worker for the task.
  2. Otherwise it tries to queue the task. An unbounded queue normally prevents growth beyond the core size.
  3. If the queue refuses the task, the pool tries to add a worker up to `maximumPoolSize`.
  4. The rejection handler handles submissions after shutdown or when neither queueing nor adding a worker succeeds.
- **Android Interview Trap:** `Executors.newFixedThreadPool(n)` uses an unbounded queue. `Executors.newCachedThreadPool()` can create many threads under load. Bound queued work and concurrency, and decide how callers handle rejection.

### Deadlocks & Prevention
For nested locks, enforce a consistent global acquisition order to prevent circular wait. If using `tryLock(long timeout, TimeUnit unit)`, handle timeout and interruption. Release locks already acquired in `finally` before retrying.

### `CompletableFuture` on Android
Java 8 introduced `CompletableFuture`. Android provides it from API 24. Check individual method levels and the [default desugaring table](https://developer.android.com/studio/write/java11-default-support-table), which does not list this class. Compose stages with `thenApply` and `thenCompose` or coordinate completion with `allOf`. Non-async callbacks can execute on the completing thread.

---

## 3. Generics, Type Erasure & Reflection

### Type Erasure & Bridge Methods
- The erasures of `List<String>` and `List<Integer>` are both `List`. A type variable erases to its leftmost bound. Compilers can insert casts and bridge methods to preserve overriding behavior.
- An ordinary list instance does not expose its element type through `getClass()`. Generic signatures on declarations can still carry type information. Pass an explicit type token when a library requires the type at runtime.
- **PECS (`? extends T` / `? super T`):** Remember *Producer Extends, Consumer Super* (see [Core Java Cheat Sheet](../Core/02_cheatsheet.md#wildcards)).

### Reflection & Dynamic Proxies (`Proxy.newProxyInstance`)
- **Reflection** inspects classes, annotations, and methods at runtime. Android frameworks increasingly replace runtime reflection with **compile-time code generation** (Dagger/Hilt/Room via **KSP**, Moshi codegen, Kotlinx Serialization) to avoid startup latency and R8 shrinking hazards.
- **Dynamic Proxy:** Retrofit uses `java.lang.reflect.Proxy.newProxyInstance` to generate runtime implementations of API interfaces.

---

## 4. ClassLoaders, JVM vs ART, DEX & Desugaring

### Android ClassLoaders
- **`BootClassLoader`:** Loads core Android/Java framework classes.
- **`PathClassLoader`:** Loads classes from the installed APK's `.dex` files.
- **`DexClassLoader`** can load code dynamically. On Android 14 or later, apps targeting API 34 or higher must mark dynamically loaded files read-only. For new files, mark them read-only after opening and before writing content. Avoid dynamic loading when possible.

### Standard JVM vs Android Runtime (ART)

| Dimension | Standard Desktop JVM (HotSpot) | Android Runtime (ART) |
| :--- | :--- | :--- |
| **Bytecode Format** | Stack-based `.class` files (one per class) | Register-based `.dex` files (consolidated string/method pools via **D8**) |
| **Compilation** | Interpreter + Tiered C1/C2 JIT | **Hybrid Interpreter + JIT + Profile-Guided AOT (`dex2oat`) + Baseline/Cloud Profiles** |
| **Shrinking / Optimization** | Typically minimal or Graal native | **R8** (tree shaking, minification, obfuscation, desugaring, class merging) |
| **Garbage Collector** | G1 / ZGC / Shenandoah | ART’s concurrent copying collector supports generational collection from Android 10. The active collector depends on runtime configuration. |

### Desugaring & Android Compatibility
When your `minSdk` is lower than the Android API level that introduced a Java language or library feature:
- **Language desugaring (automatic in D8/R8):** Lambdas, method references, `try-with-resources`, default/static interface methods are transformed into compatible bytecode automatically.
- **Core library desugaring** requires enabling the feature and adding a compatible `desugar_jdk_libs` dependency. Check the supported API list for the chosen version. Coverage includes streams, `Optional` and parts of `java.time`.

*(For a deeper dive into ART PGO, Generational GC, and Binder IPC, see [Android Binder IPC & ART Runtime Internals](../../../../engineering/growth-and-internals/04_Android_Binder_IPC_and_ART_Internals.md).)*

---

## 5. Java & Kotlin Interoperability

| Interop Topic | Behavior & Pitfall | Production Fix |
| :--- | :--- | :--- |
| **Platform types (`T!`)** | A Java platform value may be null. Assigning it to a non-null Kotlin variable can fail at runtime. | Annotate Java reference types or accept a nullable Kotlin type and handle absence. |
| **SAM conversions** | Kotlin can adapt a lambda to a Java functional interface, as in `Runnable { ... }`. | Use `fun interface` for Kotlin interfaces intended for SAM conversion. |
| **Checked exceptions** | Kotlin does not enforce checked exceptions. | Use `@Throws(IOException::class)` to expose that checked exception to Java callers when appropriate. |
| **Default arguments and companions** | Java callers normally supply all arguments and access companion functions via `Companion`. | Use `@JvmOverloads` for overloads, `@JvmStatic` for static methods or `@JvmField` for eligible properties. |
| **Java-to-Kotlin Migration** | Auto-converting Java files often leaves `!!`, mutable `var`s, and `Companion` bloat | Convert `!!` to safe handling/domain defaults, replace `Thread`/`AsyncTask` with Coroutines, and replace static helpers with top-level functions |

---

## 6. Practical Android Interview Scenarios

1. **Does `ConcurrentModificationException` prove two threads accessed a `HashMap`?**
   No. Even one thread can invalidate an iterator by modifying the map structurally outside the iterator. Detection is best effort. For shared mutable access, use `ConcurrentHashMap` or consistently synchronize access, including iteration.
2. **Why is `AsyncTask` deprecated and how should legacy Java `AsyncTask` code be migrated?**
   `AsyncTask` (deprecated in API 30) can retain an Activity through a non-static inner class and deliver stale results after configuration changes. Default execution has been serial since Android 3.0. Use a `ViewModel` with lifecycle-aware observation and an appropriate executor or coroutine scope.
3. **Why does R8 break Gson/Reflection-based Java models in release builds?**
   R8 can rename or remove members accessed only through reflection. Check library consumer rules and add narrowly scoped keep rules for required names and members. Generated adapters can reduce reliance on reflection.
