## **Delegation**

### Q42. What are delegated properties?

**Answer:**
Delegation allows property getters/setters to be handled by another object.

```kotlin
import kotlin.reflect.KProperty

class Delegate(private var storedValue: String = "initial") {
    operator fun getValue(thisRef: Any?, property: KProperty<*>): String {
        return "$storedValue (via ${property.name})"
    }

    operator fun setValue(thisRef: Any?, property: KProperty<*>, value: String) {
        storedValue = value
        println("Setting ${property.name} = $value")
    }
}

class Example {
    var prop: String by Delegate()
}

val example = Example()
println(example.prop) // initial (via prop)
example.prop = "new value" // Setting prop = new value
```

**Built-in delegates:**

**lazy:**
```kotlin
val heavyObject by lazy {
    println("Computing...")
    ExpensiveObject() // Computed once, then cached
}
```

**observable:**
```kotlin
var name: String by kotlin.properties.Delegates.observable("initial") { prop, old, new ->
    println("${prop.name}: $old -> $new")
}

name = "new value" // name: initial -> new value
```

**vetoable:**
```kotlin
var age: Int by kotlin.properties.Delegates.vetoable(0) { _, _, new ->
    new >= 0 // Veto if negative
}

age = 25 // OK
age = -5 // Vetoed, stays 25
```

**notNull:**
```kotlin
var nonNull: String by kotlin.properties.Delegates.notNull()
// println(nonNull) // ❌ Throws exception
nonNull = "value"
println(nonNull) // OK
```

---

### Q43. What is class delegation?

**Answer:**
Delegation pattern where one class implements an interface by delegating to another object.

```kotlin
interface Base {
    fun print()
    fun message(): String
}

class BaseImpl : Base {
    override fun print() {
        println("BaseImpl")
    }

    override fun message() = "Hello from Base"
}

// Delegation with 'by'
class Derived(private val base: Base) : Base by base {
    // Override specific methods if needed
    override fun print() {
        println("Derived")
        base.print()
    }

    // message() automatically delegated to base
}

val base = BaseImpl()
val derived = Derived(base)

derived.print() // Derived, BaseImpl
println(derived.message()) // Hello from Base

// Real-world example
interface Repository {
    fun save(item: String)
    fun findAll(): List<String>
}

class DatabaseRepository : Repository {
    override fun save(item: String) {
        println("Saving to database: $item")
    }

    override fun findAll(): List<String> {
        return listOf("item1", "item2")
    }
}

class CachedRepository(
    private val repository: Repository
) : Repository by repository {
    // All access must go through this wrapper. Both operations use the same JVM monitor.
    private var cache: List<String>? = null

    @Synchronized
    override fun save(item: String) {
        cache = null
        repository.save(item)
    }

    @Synchronized
    override fun findAll(): List<String> {
        return cache ?: repository.findAll().also { cache = it }
    }
}
// Caveat: When using class delegation (`by`), methods in `repository` that call other
// methods on `this` dispatch to `repository`, NOT to overrides in `CachedRepository`.
```
