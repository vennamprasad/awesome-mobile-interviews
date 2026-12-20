## **Null Safety**

### Q13. How does Kotlin handle null safety?

**Answer:**
Kotlin's type system distinguishes between nullable and non-nullable types.

```kotlin
// Non-nullable (default)
var name: String = "John"
// name = null // ❌ Compilation error

// Nullable
var nullableName: String? = "John"
nullableName = null // ✅ OK

// Safe call operator ?.
val length = nullableName?.length // null if nullableName is null

// Elvis operator ?:
val length2 = nullableName?.length ?: 0 // 0 if null

// Not-null assertion !!
// val length3 = nullableName!!.length // Would throw because nullableName is null

// Safe cast as?
val value: Any = "42"
val number: Int? = value as? Int // null because the value is a String

// Let function
nullableName?.let {
    println("Name is $it")
} // Only executes if not null
```

---

### Q14. What is the difference between `lateinit` and lazy?

**Answer:**

**lateinit:**
```kotlin
class MyActivity : Activity() {
    // For var, non-null, non-primitive properties initialized later
    lateinit var adapter: RecyclerView.Adapter<*>

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        adapter = MyAdapter() // Initialize later
    }

    fun checkInitialized() {
        if (::adapter.isInitialized) {
            // Use adapter
        }
    }
}
```

**lazy:**
```kotlin
class DataManager {
    // For val, initialized on first access
    val database: Database by lazy {
        println("Initializing database")
        Database.create() // Computed once, then cached
    }

    // Thread-safety modes
    val lazyValue by lazy(LazyThreadSafetyMode.SYNCHRONIZED) {
        // Thread-safe (default)
        expensiveComputation()
    }

    val publicationLazy by lazy(LazyThreadSafetyMode.PUBLICATION) {
        // Concurrent initializers may run. One result is published to every reader.
        expensiveComputation()
    }

    val fastLazy by lazy(LazyThreadSafetyMode.NONE) {
        // Use only when access is confined to one thread.
        simpleComputation()
    }
}
```

| Feature | lateinit | lazy |
|---------|----------|------|
| **Property type** | var | val |
| **Nullability** | Non-null | Any |
| **Types** | Non-primitive types only (no `Int`, `Boolean`, etc.) | Any type (primitives & objects) |
| **Initialization** | Explicit assignment before first read | Computed on first access |
| **Thread safety** | No automatic synchronization | JVM default is synchronized initialization. PUBLICATION can compute more than once. NONE requires thread confinement. |
| **Check initialized** | `::property.isInitialized` where accessible | `isInitialized()` on a retained `Lazy` instance |

---

### Q15. What are safe calls, elvis operator, and not-null assertions?

**Answer:**

**Safe Call Operator `?.`:**
```kotlin
val name: String? = null
val length = name?.length // null (no NPE)

// Chain safe calls
val country = user?.address?.city?.country
```

**Elvis Operator `?:`:**
```kotlin
// Provide default value if null
val length = name?.length ?: 0

// Return early
fun process(input: String?): Int {
    val value = input ?: return -1
    return value.length
}

// Throw exception
val email = user?.email ?: throw IllegalStateException("Email required")
```

**Not-Null Assertion `!!`:**
```kotlin
// Throws NPE if null - use with caution!
val length = name!!.length

// Use !! only when a proven invariant rules out null. Prefer explicit validation at Java boundaries.

// Better alternatives:
val safeLength = name?.length ?: 0 // Elvis fallback
val requiredLength = requireNotNull(name) { "Name must not be null" }.length // Throws IllegalArgumentException
val checkedLength = checkNotNull(name) { "State missing name" }.length // Throws IllegalStateException
```

**Let Function:**
```kotlin
// Execute block only if not null
name?.let {
    println("Name: $it")
    println("Length: ${it.length}")
}

// With multiple nullable values
val result = value1?.let { v1 ->
    value2?.let { v2 ->
        v1 + v2
    }
}
```

---

### Q16. What are platform types and how to handle them?

**Answer:**
Platform types are types from Java that have unknown nullability.

```java
// Java code
public class JavaClass {
    public String getName() {
        return "John"; // Could return null!
    }
}

```

```kotlin
// Kotlin code
val javaObj = JavaClass()
val name = javaObj.name // Platform type: String!

// ❌ Dangerous - might crash
// val unsafeLength = name.length // Throws if Java supplied null

// ✅ Safe handling
val safeName: String? = javaObj.name // Treat as nullable
val length = safeName?.length ?: 0

// Or use safe calls
val length2 = javaObj.name?.length ?: 0

```

Java alternatives inside a class, using JetBrains nullability annotations

```java
@org.jetbrains.annotations.Nullable
public String getOptionalName() { return null; }

@org.jetbrains.annotations.NotNull
public String getRequiredName() { return "John"; }
```
