# ☕ Core Java Interview Guide
> **Targeted for Junior – Mid-Level Android Developer Roles**
> **Note:** A solid foundation in Core Java is essential for maintaining legacy Android modules, reading AOSP/Jetpack source code, and navigating Kotlin–Java interoperability.

![Java](https://img.shields.io/badge/Language-Java-ED8B00?style=for-the-badge&logo=java&logoColor=white)
![Core](https://img.shields.io/badge/Level-Core-green?style=for-the-badge)
![OOP](https://img.shields.io/badge/Topic-OOP-blue?style=for-the-badge)

---

## 📖 Table of Contents
- [1. OOP Concepts](#1-oop-concepts)
- [2. Pass-by-Value & Object Identity (`equals` / `hashCode`)](#2-pass-by-value--object-identity-equals--hashcode)
- [3. String Handling & String Pool](#3-string-handling--string-pool)
- [4. Collections Framework & `HashMap` Internals](#4-collections-framework--hashmap-internals)
- [5. Exceptions & Resource Cleanup](#5-exceptions--resource-cleanup)
- [6. Multithreading Basics (`Thread.State`)](#6-multithreading-basics-threadstate)
- [7. Java–Kotlin Interop Basics](#7-javakotlin-interop-basics)

---

## 🧩 Interview Questions (Q&A)

### 1. OOP Concepts

#### Four Pillars of OOP
1. **Encapsulation:** Wrapping state (fields) and behavior (methods) together while restricting direct access (`private` fields with controlled accessors).
2. **Inheritance:** Deriving a specialized class from a base class (`extends`) to reuse or specialize behavior (prefer composition over deep inheritance hierarchies).
3. **Polymorphism:** One interface, multiple implementations — **compile-time** (method overloading) and **runtime** (method overriding / dynamic dispatch).
4. **Abstraction:** Exposing essential behavior contracts while hiding implementation details (`abstract` classes and `interface`s).

#### Overloading vs Overriding
- **Overloading:** Same method name, different parameter list (type, count, or order) within the same class/hierarchy. Resolved at compile time.
- **Overriding:** A subclass can override an accessible instance method with a compatible subsignature and return type. Use `@Override` to have the compiler check it. Ordinary virtual calls select the implementation at runtime.

#### Abstract Class vs Interface
- **Abstract Class:** Can hold instance state (non-final fields) and constructors; models an **"Is-a"** relationship; single inheritance only in Java.
- **Interface:** Behavioral contract (**"Can-do"** capability, e.g., `Comparable`, `Closeable`); a class can implement multiple interfaces. Supports `default` and `static` methods (Java 8+) and `private` helper methods (Java 9+), but cannot hold instance fields.

---

### 2. Pass-by-Value & Object Identity (`equals` / `hashCode`)

#### Is Java Pass-by-Value or Pass-by-Reference?
Java is **strictly pass-by-value**:
- For primitives (`int`, `boolean`), a copy of the value is passed.
- For object references, a **copy of the reference (pointer)** is passed. Mutating the object's fields inside a method is visible to the caller, but reassigning the parameter variable itself does not change the caller's reference.

#### What is the `equals()` and `hashCode()` Contract?
- If `a.equals(b)` is `true`, then `a.hashCode() == b.hashCode()` **must** be `true`.
- If `a.hashCode() == b.hashCode()`, `a.equals(b)` does *not* have to be `true` (hash collision).
- **Android Interview Trap:** Override `hashCode()` consistently with `equals()`. Otherwise `HashMap` and `HashSet` may miss equal keys. `DiffUtil` asks its callback to compare item identity and contents. It has no built-in hash lookup requirement.

---

### 3. String Handling & String Pool

#### Why are `String`s Immutable?
Once created, a `String`'s character/byte sequence cannot change. This guarantees thread safety without synchronization, allows safe caching in the **String Pool** (interning), prevents hashcode invalidation when used as `HashMap` keys, and protects sensitive parameters (URLs, file paths, class names) from mutation after validation.

#### String vs `StringBuffer` vs `StringBuilder`
- **`String`** is immutable. Appending one character at a time with `s += c` can copy a total of $O(n^2)$ characters across $n$ iterations.
- **`StringBuilder`** is mutable and unsynchronized. Prefer it for local string construction.
- **`StringBuffer`** synchronizes individual operations. Coordinate compound updates separately.

#### String Pool & `intern()`
Equal string literals share a canonical instance. `new String("android")` creates a distinct instance. Calling `intern()` returns the canonical reference.

---

### 4. Collections Framework & `HashMap` Internals

#### `ArrayList` vs `LinkedList`
- **`ArrayList`:** Backed by a contiguous array. Fast random access (`get(i)` is $O(1)$) and cache-friendly; amortized $O(1)$ append ($O(n)$ when resizing); $O(n)$ middle insertion/deletion due to shifting.
- **`LinkedList`:** Doubly-linked nodes. $O(1)$ insertion/deletion at known ends/iterators, $O(n)$ random access, high per-node pointer memory overhead. Almost never preferred over `ArrayList` or `ArrayDeque` on Android.

#### `HashMap` vs `Hashtable` vs `ConcurrentHashMap`
- **`HashMap`:** Non-synchronized, allows one `null` key and multiple `null` values.
  - *Internals:* The default initial capacity is 16 and load factor is 0.75. In OpenJDK 21, inserting into a long bucket can convert it to a red-black tree once table capacity reaches 64. Lookup can still be linear for equal hashes without a usable key ordering. Android implementations can differ.
- **`Hashtable`** is a legacy synchronized map that rejects null keys and values. Consider `ConcurrentHashMap` for concurrent access.

#### `Set` Implementations
- **`HashSet`:** Backed by `HashMap`; unique elements, **no ordering guarantee**.
- **`LinkedHashSet`:** Preserves **insertion order** via a doubly-linked list across buckets.
- **`TreeSet`** uses a `TreeMap`. Elements comparing as zero count as duplicates. `add`, `remove` and `contains` take $O(\log n)$ comparisons.

---

### 5. Exceptions & Resource Cleanup

#### `Throwable` Hierarchy: `Error` vs Checked vs Unchecked
- **`Error` (Unchecked):** Serious runtime/JVM failures not meant to be caught by normal app logic (e.g., `OutOfMemoryError`, `StackOverflowError`).
- **Checked exceptions** include `Exception` and its subclasses outside the `RuntimeException` hierarchy. Catch or declare checked exceptions such as `IOException` that can escape a method body.
- **Unchecked `RuntimeException`:** Programming/state errors (e.g., `NullPointerException`, `IllegalStateException`).

#### `final` vs `finally` vs `finalize()`
- **`final`:** Modifier preventing variable reassignment, method overriding, or class inheritance.
- **`finally`:** Block guaranteed to run after `try`/`catch` (unless the JVM/process exits abruptly) for cleanup.
- **`finalize()`** is deprecated and marked for removal in Java 21. It may never run. Use `try`-with-resources for deterministic cleanup of `AutoCloseable` resources. Automatic `Cleaner` actions (Java 9+, Android API 33+) are a fallback with unspecified timing.

---

### 6. Multithreading Basics (`Thread.State`)

#### Java Thread Lifecycle (`Thread.State`)
Java defines six explicit states in `Thread.State` (note there is no separate `RUNNING` enum—both ready-to-run and executing threads are `RUNNABLE`):
A typical path is `NEW` → `RUNNABLE` → `TERMINATED`. A thread may also become `BLOCKED`, `WAITING` or `TIMED_WAITING` and resume execution.

#### `wait()` vs `sleep()`
- **`Object.wait()`** requires ownership of the target monitor. It releases only that monitor and reacquires it before returning or throwing `InterruptedException` after a wait. Check the condition in a `while` loop because wakeups can be spurious. Notification also requires ownership of that monitor.
- **`Thread.sleep(ms)`** pauses the current thread without releasing held locks. Avoid sleeping on Android’s main thread because blocking can cause jank or an ANR.

---

### 7. Java–Kotlin Interop Basics

- **Nullability annotations** such as `androidx.annotation.Nullable` and `NonNull` clarify Java contracts. Unannotated reference types generally appear as platform types (`String!`). Treating a null platform value as non-null can fail at runtime.
- **SAM Conversions:** Single-Abstract-Method Java interfaces (`Runnable`, `View.OnClickListener`) can be implemented in Kotlin using concise lambda syntax (`view.setOnClickListener { ... }`).

> Continue to [02. Core Java Cheat Sheet](./02_cheatsheet.md) or [Advanced Java & ART Internals](../Advanced/01_advanced_java.md).
