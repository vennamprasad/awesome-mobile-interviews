# ☕ Java for Android Engineers

> **Comprehensive review of Core and Advanced Java concepts required for Android platform internals, legacy codebases, Java–Kotlin interoperability, and JVM/ART technical interviews.**

![Java](https://img.shields.io/badge/Language-Java-ED8B00?style=for-the-badge&logo=java)
![JVM](https://img.shields.io/badge/Runtime-ART_%2F_JVM-blue?style=for-the-badge)
![Legacy](https://img.shields.io/badge/Scope-Core_&_Advanced-green?style=for-the-badge)

---

## 📖 Module Contents

| Guide | Description | Key Topics |
| :--- | :--- | :--- |
| **[Core Java Guide](./Core/01_core_java.md)** | Fundamentals of Java in Android development. | OOP, Pass-by-value, `equals()` & `hashCode()`, String pool, Exception hierarchy (`AutoCloseable`), `HashMap` internals, `Thread.State`, Java–Kotlin interop basics. |
| **[Java Cheat Sheet](./Core/02_cheatsheet.md)** | Quick-reference formula sheet. | Primitives, access modifiers, Collections Big-O, Concurrency, Java 8 Streams/Optional, Stack vs Heap, Generics PECS, Desugaring & `@Jvm*` annotations. |
| **[Advanced Java & ART Internals](./Advanced/01_advanced_java.md)** | Concurrency, memory model, and runtime internals. | JMM (`volatile`, `happens-before`), `ThreadPoolExecutor`, Type Erasure, ClassLoaders, JVM vs ART/DEX/Desugaring, Java–Kotlin interop (`T!`, SAM, migration). |

---

## 🧠 Java vs Kotlin Mental Model Bridge

| Java Concept | Kotlin Equivalent | Architectural Difference |
| :--- | :--- | :--- |
| `final class` | `class` (default closed) | Classes are final by default in Kotlin, requiring `open` to inherit |
| `static` methods/fields | `companion object` / top-level | Kotlin avoids static members in favor of objects and package-level functions |
| Checked Exceptions (`throws IOException`) | Unchecked only (`@Throws` for Java) | Kotlin eliminates checked exceptions to reduce ceremony |
| `interface` with default methods | `interface` with implementation | Kotlin interfaces support concrete functions directly |
| Anonymous Inner Classes / SAM | Lambdas / Higher-order functions | Kotlin provides clean closure syntax with `inline` function optimization |

*(Continue to [01. Kotlin Mastery](../01_kotlin/README.md) for modern Android Kotlin & Coroutines patterns.)*
