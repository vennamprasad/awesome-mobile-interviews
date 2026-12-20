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
- **Visibility & Ordering (`volatile`):** `volatile` inserts memory barriers that prevent instruction reordering around the read/write and establish a **`happens-before`** relationship—any write to a `volatile` variable happens-before every subsequent read of that variable by another thread. It does **not** make compound operations like `count++` atomic; use `AtomicInteger` or `synchronized` for that.

### `WeakReference` vs `SoftReference` vs `PhantomReference`
- **Strong Reference:** Never collected while reachable from a GC Root.
- **`WeakReference`:** Reclaimed on the **next GC cycle** once no strong references remain. Useful for avoiding Context/Listener leaks when an external owner holds the strong reference.
- **`SoftReference`:** Reclaimed when memory pressure increases. **Android Warning:** Android ART/Dalvik reclaims `SoftReference`s aggressively to preserve app heap headroom; official Android guidance explicitly recommends **`android.util.LruCache`** (backed by strong references with a deterministic byte-size limit) instead of `SoftReference` for image/data caching.
- **`PhantomReference`:** Enqueued into a `ReferenceQueue` *after* the object is finalized/reclaimed (`get()` always returns `null`), used for deterministic native resource cleanup.

---

## 2. Concurrency, Thread Pools & Synchronization

### `volatile` vs `synchronized` vs `ReentrantLock` / Atomics
- **`volatile`:** Visibility and ordering only; lock-free.
- **`synchronized`:** Mutual exclusion + visibility + ordering via intrinsic object monitors; reentrant.
- **`ReentrantLock`:** Explicit lock supporting `tryLock(timeout)` (critical for deadlock avoidance), fairness policies, interruptible locking (`lockInterruptibly()`), and multiple `Condition` queues.
- **`Atomic*` (`AtomicInteger`, `AtomicReference`):** Lock-free Compare-And-Swap (CAS) CPU instructions; ideal for counters and single-reference state swaps.
- **Coordination Primitives:** `CountDownLatch` (one-shot barrier), `CyclicBarrier` (reusable barrier), `Semaphore` (bounding concurrent access permits).

### `ThreadPoolExecutor` Internals (vs `Thread` & `Executors`)
- Creating raw `Thread` objects incurs OS thread allocation and stack memory overhead (stack sizes vary by ABI and OS/ART configuration).
- `ThreadPoolExecutor(corePoolSize, maximumPoolSize, keepAliveTime, unit, workQueue, handler)` manages worker reuse:
  1. New tasks spawn threads up to `corePoolSize`.
  2. Additional tasks are queued in `workQueue`.
  3. Only when `workQueue` is full do threads scale up to `maximumPoolSize`.
  4. Beyond `maximumPoolSize`, `RejectedExecutionHandler` runs (`AbortPolicy`, `CallerRunsPolicy`, etc.).
- **Android Interview Trap:** `Executors.newFixedThreadPool()` uses an unbounded `LinkedBlockingQueue` (risks OOM under bursty producers), and `Executors.newCachedThreadPool()` uses `Integer.MAX_VALUE` max threads (risks thread/OOM exhaustion). Prefer bounded pools or **Kotlin Coroutines** (`Dispatchers.IO` / `Default`).

### Deadlocks & Prevention
Deadlock occurs when four Coffman conditions hold simultaneously (Mutual Exclusion, Hold and Wait, No Preemption, Circular Wait). Prevent deadlocks by enforcing a **global lock acquisition order** or using `ReentrantLock.tryLock(timeout)` to back off safely.

### `CompletableFuture` on Android
Introduced in Java 8 (available on Android API 24+ or via core library desugaring). Supports non-blocking composition (`thenApply`, `thenCompose`, `allOf`), though modern Android codebases strongly prefer **Kotlin Coroutines** for structured cancellation and lifecycle integration.

---

## 3. Generics, Type Erasure & Reflection

### Type Erasure & Bridge Methods
- Java generics are a **compile-time** feature: the compiler erases type parameters (`List<String>` and `List<Integer>` both become raw `List` in bytecode) and inserts casts where needed, plus synthetic **bridge methods** when overriding parameterized signatures.
- **Consequences:** You cannot inspect `T` at runtime (`new T()`, `x instanceof T`, `T.class`), which is why JSON libraries require `Class<T>` / `TypeToken<T>` and why Kotlin introduced `inline fun <reified T>`.
- **PECS (`? extends T` / `? super T`):** Remember *Producer Extends, Consumer Super* (see [Core Java Cheat Sheet](../Core/02_cheatsheet.md#wildcards)).

### Reflection & Dynamic Proxies (`Proxy.newProxyInstance`)
- **Reflection** inspects classes, annotations, and methods at runtime. Android frameworks increasingly replace runtime reflection with **compile-time code generation** (Dagger/Hilt/Room via **KSP**, Moshi codegen, Kotlinx Serialization) to avoid startup latency and R8 shrinking hazards.
- **Dynamic Proxy:** Retrofit uses `java.lang.reflect.Proxy.newProxyInstance` to generate runtime implementations of API interfaces.

---

## 4. ClassLoaders, JVM vs ART, DEX & Desugaring

### Android ClassLoaders
- **`BootClassLoader`:** Loads core Android/Java framework classes.
- **`PathClassLoader`:** Loads classes from the installed APK's `.dex` files.
- **`DexClassLoader`:** Historically loaded `.dex`/`.apk`/`.jar` files from external paths (note: Android 14+ enforces `READ_ONLY` restrictions on dynamically loaded code via `SecurityException`).

### Standard JVM vs Android Runtime (ART)

| Dimension | Standard Desktop JVM (HotSpot) | Android Runtime (ART) |
| :--- | :--- | :--- |
| **Bytecode Format** | Stack-based `.class` files (one per class) | Register-based `.dex` files (consolidated string/method pools via **D8**) |
| **Compilation** | Interpreter + Tiered C1/C2 JIT | **Hybrid Interpreter + JIT + Profile-Guided AOT (`dex2oat`) + Baseline/Cloud Profiles** |
| **Shrinking / Optimization** | Typically minimal or Graal native | **R8** (tree shaking, minification, obfuscation, desugaring, class merging) |
| **Garbage Collector** | G1 / ZGC / Shenandoah | **Generational Concurrent Copying (CC) / Concurrent Mark-Compact (CMC)** (Android 10–14+) |

### Desugaring & Android Compatibility
When your `minSdk` is lower than the Android API level that introduced a Java language or library feature:
- **Language desugaring (automatic in D8/R8):** Lambdas, method references, `try-with-resources`, default/static interface methods are transformed into compatible bytecode automatically.
- **API desugaring (`coreLibraryDesugaringEnabled = true`):** Backports standard library APIs like `java.time.*`, `java.util.Optional`, `java.util.stream.*`, and `ConcurrentHashMap` fixes to older Android versions.

*(For a deeper dive into ART PGO, Generational GC, and Binder IPC, see [Android Binder IPC & ART Runtime Internals](../../../../engineering/growth-and-internals/04_Android_Binder_IPC_and_ART_Internals.md).)*

---

## 5. Java & Kotlin Interoperability

| Interop Topic | Behavior & Pitfall | Production Fix |
| :--- | :--- | :--- |
| **Platform Types (`T!`)** | Unannotated Java types have unknown nullability in Kotlin; assigning `null` to a non-null Kotlin `val` crashes at runtime | Annotate Java APIs with `@Nullable` / `@NonNull`, or validate immediately at the Kotlin boundary |
| **SAM Conversions** | Kotlin converts single-method Java interfaces to lambdas automatically (`Runnable { ... }`) | For Kotlin interfaces, declare `fun interface` to get SAM support |
| **Checked Exceptions** | Kotlin treats all exceptions as unchecked; Java callers won't see `throws` unless annotated | Add `@Throws(IOException::class)` on Kotlin methods called from Java |
| **Default Arguments & Companions** | Java doesn't see Kotlin default parameters or `companion object` methods as static | Add `@JvmOverloads`, `@JvmStatic`, and `@JvmField` on shared Java/Kotlin boundaries |
| **Java-to-Kotlin Migration** | Auto-converting Java files often leaves `!!`, mutable `var`s, and `Companion` bloat | Convert `!!` to safe handling/domain defaults, replace `Thread`/`AsyncTask` with Coroutines, and replace static helpers with top-level functions |

---

## 6. Practical Android Interview Scenarios

1. **Why did `ConcurrentModificationException` or an infinite loop happen in a `HashMap` accessed from two threads?**
   `HashMap` is not thread-safe; concurrent structural modifications without synchronization corrupt iteration/buckets (on older JVMs, resizing cycles could even spin CPU at 100%). Use `ConcurrentHashMap` or confine access to a single thread/coroutine lock.
2. **Why is `AsyncTask` deprecated and how should legacy Java `AsyncTask` code be migrated?**
   `AsyncTask` (deprecated in API 30) leaked enclosing `Activity` references via implicit inner-class `this`, ignored configuration changes, and serialized tasks on a single background executor by default. Migrate to **`ViewModel` + Kotlin Coroutines** (or `ExecutorService` + `Handler` / `ListenableFuture` in pure Java).
3. **Why does R8 break Gson/Reflection-based Java models in release builds?**
   R8 renames/removes fields and constructors unless referenced directly or kept via `@Keep` / ProGuard rules. Prefer compile-time codegen (Kotlinx Serialization or Moshi `codegen`) over reflection.
