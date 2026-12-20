# ☕ Core Java Cheat Sheet for Android Developers

> **Quick Reference**: Essential syntax, concepts, and APIs for coding interviews.

---

## 🏗️ 1. Basics & Syntax

### Primitives
Defaults apply to fields and array elements. Local variables must be definitely assigned before use.

| Type | Value width (bytes) | Range or precision | Default |
| :--- | :---: | :--- | :---: |
| `byte` | 1 | -128 to 127 | 0 |
| `short` | 2 | -32,768 to 32,767 | 0 |
| `int` | 4 | -2^31 to 2^31-1 | 0 |
| `long` | 8 | -2^63 to 2^63-1 | 0L |
| `float` | 4 | ~7 decimal digits | 0.0f |
| `double`| 8 | ~15 decimal digits | 0.0d |
| `char` | 2 | UTF-16 code unit, 0 to 65,535 | `'\u0000'` |
| `boolean` | Unspecified | true / false | false |

### Wrapper Classes (Auto-boxing/Unboxing)
*   `Integer`, `Double`, `Boolean` etc. are Objects.
*   For two `Integer` references, `==` tests identity. Use `java.util.Objects.equals(a, b)` for null-safe value comparison where available. Comparing an `Integer` with an `int` unboxes it, which fails for null.

### String Immutability
*   `String` is **immutable**. Modifications create new objects.
*   `StringBuilder` is mutable and unsynchronized.
*   `StringBuffer` synchronizes individual operations.
*   **String Pool**: Literals (`"Hello"`) are cached. `new String("Hello")` forces new heap object.

---

## 🧬 2. Object Oriented Programming (OOP)

### Access Modifiers
For members of an accessible class, the subclass column assumes another package. There, a subclass accessing a protected instance member through an expression must use a receiver typed as that subclass or a subtype. Private access also extends across nested classes in the same top-level declaration.

| Modifier | Class | Package | Subclass | World |
| :--- | :---: | :---: | :---: | :---: |
| `public` | ✅ | ✅ | ✅ | ✅ |
| `protected`| ✅ | ✅ | ✅ | ❌ |
| Package-private (no modifier) | ✅ | ✅ | ❌ | ❌ |
| `private` | ✅ | ❌ | ❌ | ❌ |

### Keywords
*   A `static` method belongs to the class. It can access instance members through an explicit receiver.
*   **`final`**:
    *   A variable can be assigned only once. A referenced object may still change.
    *   *Method*: Cannot be overridden.
    *   *Class*: Cannot be subclassed (e.g., `String`).
*   **`abstract`**: Class cannot be instantiated. Can have abstract (no body) and concrete methods.
*   **`interface`**: Contract. All vars are `public static final`. Methods `public abstract` (pre-Java 8). Java 8+ allows `default` and `static` methods.

### Polymorphism
*   **Overloading** (Compile-time): Same method name, different parameters.
*   **Overriding** allows a subclass to specialize an inherited instance method with a compatible signature and return type. Use `@Override`.

---

## 📦 3. Collections Framework (Big O)

Assume constant-time key comparisons and hashing. List removal below searches by value. For maps, Add means `put` and Contains means `containsKey`. Hash collection costs assume well-distributed hashes and amortize resizing.

| Interface | Implementation | Get | Add | Contains | Remove | Notes |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **List** | `ArrayList` | O(1) | O(1)* | O(n) | O(n) | Amortized O(1) append (resize is O(n)); positional `add(idx, val)` is O(n). |
| | `LinkedList` | O(n) | O(1) | O(n) | O(n) | Append at the tail. Unlinking at a known end or positioned iterator takes O(1). |
| **Set** | `HashSet` | - | O(1)* | O(1)* | O(1)* | No iteration order guarantee. Collisions can cause linear searches. |
| | `TreeSet` | - | O(log n) | O(log n) | O(log n) | Sorted (Red-Black Tree). |
| | `LinkedHashSet` | - | O(1)* | O(1)* | O(1)* | Insertion order preserved. |
| **Map** | `HashMap` | O(1)* | O(1)* | O(1)* | O(1)* | A lookup can still take O(n) in a tree bin. |
| | `TreeMap` | O(log n) | O(log n) | O(log n) | O(log n) | Sorted by Key. |
| | `LinkedHashMap` | O(1)* | O(1)* | O(1)* | O(1)* | Order preserved (Insert or Access — useful for `LruCache`). |

### Comparison
*   **Comparable**: `compareTo(obj)` (Natural ordering, implemented by class).
*   **Comparator**: `compare(obj1, obj2)` (Custom ordering, passed to Collection).

---

## ⚡ 4. Concurrency

### Threads
*   **`extends Thread`**: Limit inheritance.
*   **`implements Runnable`**: Better, separates task from runner.
*   **`implements Callable<T>`**: Like Runnable but returns result/throws Exception.

### Synchronization
*   A `synchronized` instance method locks `this`.
*   A `synchronized` block locks the specified object for the block.
*   **`static synchronized`**: Locks the `Class` object (Global lock for class).

### Volatile
*   A volatile write happens-before every subsequent read of the same variable in synchronization order.
*   Individual volatile reads and writes are atomic. Compound updates such as `count++` still need coordination.

### ExecutorService
*   `Executors.newFixedThreadPool(n)` reuses up to `n` workers.
*   `Executors.newCachedThreadPool()` reuses idle threads and creates more as needed.
*   `Executors.newSingleThreadExecutor()` executes tasks sequentially.

---

## 🌊 5. Java 8+ Features

### Functional Interfaces
A non-sealed interface with one logical abstract method after combining override-equivalent declarations and excluding methods matching public instance methods of `Object`.
*   `Predicate<T>`: `T -> boolean` (e.g., filter).
*   `Consumer<T>`: `T -> void` (e.g., forEach).
*   `Function<T, R>`: `T -> R` (e.g., map).
*   `Supplier<T>`: `() -> T` (e.g., factories).

### Streams API
This method excerpt assumes a `List<User> users` with non-null elements, accessible integer `age` fields and non-null `String` results from `getName()`. Import `java.util.List` and `java.util.stream.Collectors`. Streams and Optional require platform support or compatible core library desugaring.
```java
List<String> names = users.stream()           // Source
    .filter(u -> u.age > 18)                  // Intermediate (Lazy)
    .map(User::getName)                       // Intermediate (Lazy)
    .sorted()                                 // Intermediate (Lazy)
    .collect(Collectors.toList());            // Terminal (Eager)
```
*   **Intermediate**: `filter`, `map`, `flatMap`, `distinct`, `sorted`, `peek`, `limit`.
*   **Terminal**: `collect`, `forEach`, `reduce`, `count`, `anyMatch`, `findFirst`.

### Optional
`java.util.Optional` represents a present value or absence. This excerpt assumes a nullable `String name` and an import of `java.util.Optional`.
```java
Optional<String> optionalName = Optional.ofNullable(name);
String safeName = optionalName.orElse("Unknown");
optionalName.ifPresent(System.out::println);
```

---

## 🧱 6. Memory Model

### Stack vs Heap & Class Metadata
*   **Stack:** Stores method frames, local primitives, and *references* to objects. Thread-private.
*   **Heap:** The JVM allocates objects and arrays on the shared heap. Static fields can hold primitive values or references. The JVM specification describes a method area for class metadata. Physical layout depends on the runtime.

### Garbage Collection Roots
Examples of strong paths that can keep objects alive include live local references in active frames, static references of reachable classes and strong JNI local or global references. Weak JNI global references do not keep their targets alive.

---

## 🧩 7. Generics

### Types
*   `E`: Element (Collection)
*   `K`, `V`: Key, Value
*   `T`: Type

### Wildcards
*   `List<?>` has an unknown element type. Read as `Object`. A mutable list can still be cleared.
*   `List<? extends Number>` produces values readable as `Number`. The element type could be `Double`, so adding an arbitrary `Integer` is unsafe.
*   `List<? super Integer>` accepts `Integer` if insertion is supported. Read as `Object` because the list could be a `List<Object>`.
> **PECS**: Producer Extends, Consumer Super.

---

## 🛠️ 8. Common Code Snippets

### Singleton (Double-Checked Locking)
```java
public class Singleton {
    private static volatile Singleton instance;
    private Singleton() {}

    public static Singleton getInstance() {
        if (instance == null) {
            synchronized (Singleton.class) {
                if (instance == null) {
                    instance = new Singleton();
                }
            }
        }
        return instance;
    }
}
```

### Try-with-Resources (AutoCloseable)
This method excerpt assumes `java.io.*` imports, a `String path` parameter, a `String` return type and `throws IOException`. The result can be null for an empty file.
```java
// Automatically closes stream (even if exception occurs)
try (BufferedReader br = new BufferedReader(new FileReader(path))) {
    return br.readLine();
}
```

---

## 🤖 9. Android Compatibility & Kotlin Interop Quick Reference

### Core Library Desugaring (D8 / AGP)
*   Enable `isCoreLibraryDesugaringEnabled = true` in Kotlin DSL and add a compatible `com.android.tools:desugar_jdk_libs` dependency for supported APIs such as `Optional`, streams and parts of `java.time`. Check the [support table](https://developer.android.com/studio/write/java11-default-support-table) for individual members. `CompletableFuture` starts at Android API 24 and is absent from that default table.

### Essential Kotlin–Java Interop Annotations
*   `@JvmOverloads`: Generates Java overloaded methods for Kotlin functions/constructors with default parameter values.
*   `@JvmStatic`: Exposes `companion object` / `object` methods as true static methods to Java callers.
*   `@JvmField`: Exposes a Kotlin property directly as a Java field without generating getter/setter methods.
*   `@Throws(IOException::class)` declares `IOException` in the JVM signature when Java callers should handle or declare that checked exception.
