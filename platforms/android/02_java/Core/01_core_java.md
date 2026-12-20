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
- **Overriding:** Subclass provides a specific implementation for a method with the exact same signature (`@Override`). Resolved at runtime via virtual method table dispatch.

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
- **Android Interview Trap:** Overriding `equals()` without overriding `hashCode()` breaks `HashMap`, `HashSet`, and `DiffUtil` hash-based lookups because two logically equal objects land in different hash buckets.

---

### 3. String Handling & String Pool

#### Why are `String`s Immutable?
Once created, a `String`'s character/byte sequence cannot change. This guarantees thread safety without synchronization, allows safe caching in the **String Pool** (interning), prevents hashcode invalidation when used as `HashMap` keys, and protects sensitive parameters (URLs, file paths, class names) from mutation after validation.

#### String vs `StringBuffer` vs `StringBuilder`
- **`String`:** Immutable; repeated `+` concatenation in loops creates $O(n^2)$ transient copies.
- **`StringBuilder`:** Mutable, unsynchronized, fastest — standard choice for single-threaded/local string building.
- **`StringBuffer`:** Mutable, `synchronized` (legacy thread-safe alternative; slower due to lock overhead).

#### String Pool & `intern()`
String literals (`"android"`) live in the JVM/ART String Pool and share a single instance. `new String("android")` forces a separate heap object unless `.intern()` is called to return the pooled canonical reference.

---

### 4. Collections Framework & `HashMap` Internals

#### `ArrayList` vs `LinkedList`
- **`ArrayList`:** Backed by a contiguous array. Fast random access (`get(i)` is $O(1)$) and cache-friendly; amortized $O(1)$ append ($O(n)$ when resizing); $O(n)$ middle insertion/deletion due to shifting.
- **`LinkedList`:** Doubly-linked nodes. $O(1)$ insertion/deletion at known ends/iterators, $O(n)$ random access, high per-node pointer memory overhead. Almost never preferred over `ArrayList` or `ArrayDeque` on Android.

#### `HashMap` vs `Hashtable` vs `ConcurrentHashMap`
- **`HashMap`:** Non-synchronized, allows one `null` key and multiple `null` values.
  - *Internals:* Stores entries in an array of buckets (`Node<K, V>`), default capacity 16, load factor `0.75`. In Java 8+, when a bucket's collision chain exceeds 8 entries (and table capacity $\ge 64$), it converts from a linked list to a balanced red-black tree, bounding worst-case lookup to $O(\log n)$ instead of $O(n)$.
- **`Hashtable`:** Legacy synchronized map; locks the whole table on every call; disallows `null` keys/values. Replaced by **`ConcurrentHashMap`**.

#### `Set` Implementations
- **`HashSet`:** Backed by `HashMap`; unique elements, **no ordering guarantee**.
- **`LinkedHashSet`:** Preserves **insertion order** via a doubly-linked list across buckets.
- **`TreeSet`:** Backed by `TreeMap` (Red-Black Tree); keeps unique elements **sorted** ($O(\log n)$ operations).

---

### 5. Exceptions & Resource Cleanup

#### `Throwable` Hierarchy: `Error` vs Checked vs Unchecked
- **`Error` (Unchecked):** Serious runtime/JVM failures not meant to be caught by normal app logic (e.g., `OutOfMemoryError`, `StackOverflowError`).
- **Checked `Exception`:** Subclasses of `Exception` (excluding `RuntimeException`) verified at compile time (e.g., `IOException`). Callers must catch or declare `throws`.
- **Unchecked `RuntimeException`:** Programming/state errors (e.g., `NullPointerException`, `IllegalStateException`).

#### `final` vs `finally` vs `finalize()`
- **`final`:** Modifier preventing variable reassignment, method overriding, or class inheritance.
- **`finally`:** Block guaranteed to run after `try`/`catch` (unless the JVM/process exits abruptly) for cleanup.
- **`finalize()`:** Legacy `Object` hook invoked non-deterministically by GC before reclamation. **Deprecated since Java 9** (causes GC delays and resurrection bugs). Use **`AutoCloseable` with `try-with-resources`** (supported on Android via D8/desugaring across modern APIs) or `java.lang.ref.Cleaner` (Java 9+ / API 33+).

---

### 6. Multithreading Basics (`Thread.State`)

#### Java Thread Lifecycle (`Thread.State`)
Java defines six explicit states in `Thread.State` (note there is no separate `RUNNING` enum—both ready-to-run and executing threads are `RUNNABLE`):
`NEW` $\rightarrow$ `RUNNABLE` $\leftrightarrow$ `BLOCKED` / `WAITING` / `TIMED_WAITING` $\rightarrow$ `TERMINATED`.

#### `wait()` vs `sleep()`
- **`Object.wait()`:** Releases the monitor lock held on the target object and suspends until `notify()`/`notifyAll()` (must be called inside a `synchronized` block).
- **`Thread.sleep(ms)`:** Pauses the current thread **without releasing any held locks**. Never call on Android's main thread (causes ANRs).

---

### 7. Java–Kotlin Interop Basics

- **Nullability Annotations:** Annotate Java public APIs with `@Nullable` and `@NonNull` (`androidx.annotation.*`). Without them, Kotlin treats Java return/parameter types as **platform types** (`String!`), bypassing compile-time null checks.
- **SAM Conversions:** Single-Abstract-Method Java interfaces (`Runnable`, `View.OnClickListener`) can be implemented in Kotlin using concise lambda syntax (`view.setOnClickListener { ... }`).

> Continue to [02. Core Java Cheat Sheet](./02_cheatsheet.md) or [Advanced Java & ART Internals](../Advanced/01_advanced_java.md).
