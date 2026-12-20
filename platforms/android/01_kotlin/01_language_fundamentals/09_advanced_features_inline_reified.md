## **Advanced Features**

### Q44. What are inline classes (value classes)?

**Answer:**
Value classes wrap a single value and let the compiler use the underlying representation in supported contexts.
They can reduce or remove wrapper allocations, but they may still be boxed for generics, nullable types, interfaces, reflection, or platform boundaries.

```kotlin
@JvmInline
value class UserId(val id: Long)

@JvmInline
value class Password(val value: String)

// Type safety
fun getUser(userId: UserId): User = User(userId)
fun setPassword(password: Password) {}

// Cannot accidentally mix types
val userId = UserId(123)
val password = Password("secret")

// getUser(123) // ❌ Error - need UserId
getUser(userId) // ✅ OK

// The compiler may keep the underlying representation unboxed in direct calls.
// It may box the value in generic, nullable, or interface contexts.

// Benefits:
// 1. Type safety
// 2. Potentially less allocation overhead
// 3. Named types

// Restrictions:
// - Must have single primary constructor val property
// - Supports `init` blocks and secondary properties/methods (since Kotlin 1.4.30 / 1.5)
// - Cannot extend other classes (can implement interfaces)

// Use cases:
@JvmInline
value class Meters(val value: Double)

@JvmInline
value class Kilometers(val value: Double)

fun distance(meters: Meters): Kilometers {
    return Kilometers(meters.value / 1000)
}
```

---

### Q45. What is `reified` type parameter?

**Answer:**
An inline function can use a `reified` type parameter for runtime checks such as `value is T`. For `T = List<String>`, this checks the list type only. Element types remain erased.

```kotlin
// Without reified - type erased at runtime
fun <T> genericFunction(value: Any): Boolean {
    // return value is T // ❌ Error - cannot check type
    return false
}

// With reified - type available at runtime
inline fun <reified T> isType(value: Any): Boolean {
    return value is T // ✅ OK
}

println(isType<String>("Hello")) // true
println(isType<Int>("Hello")) // false

// Real-world examples:

// 1. Type-safe casting
inline fun <reified T> Any.safeCast(): T? {
    return this as? T
}

val number: Int? = "123".safeCast() // null

// 2. Starting Activity in Android
inline fun <reified T : Activity> Activity.startActivity() {
    val intent = Intent(this, T::class.java)
    startActivity(intent)
}

// Usage inside an Activity
startActivity<MainActivity>()

// 3. JSON parsing (reuse a shared Gson instance rather than allocating per call;
//    for generic types like List<User>, use TypeToken)
val sharedGson = Gson()
inline fun <reified T> String.fromJson(gson: Gson = sharedGson): T {
    return gson.fromJson(this, object : com.google.gson.reflect.TypeToken<T>() {}.type)
}

val user: User = jsonString.fromJson()

// 4. Type filtering
inline fun <reified T> List<*>.filterIsInstanceTyped(): List<T> {
    return filterIsInstance<T>()
}

val mixed: List<Any> = listOf(1, "two", 3, "four")
val strings: List<String> = mixed.filterIsInstanceTyped()
// ["two", "four"]
```

---

### Q46. What are sealed interfaces?

**Answer:**
Sealed interfaces restrict implementation to known subclasses (like sealed classes).

```kotlin
// Sealed class
sealed class Result {
    data class Success(val data: String) : Result()
    data class Error(val message: String) : Result()
}

// Sealed interface (Kotlin 1.5+)
sealed interface DataState

data class Loading(val progress: Int) : DataState
data class Success(val data: String) : DataState
data class Error(val error: Throwable) : DataState

// Can also implement in enums
enum class NetworkState : DataState {
    IDLE,
    CONNECTING
}

// Benefits over sealed class:
// 1. Can implement multiple sealed interfaces
sealed interface UiState
sealed interface LoadingState

data class LoadingData(val progress: Int) : UiState, LoadingState

// 2. More flexible hierarchy
sealed interface Shape {
    val area: Double
}

sealed interface ColoredShape : Shape {
    val color: String
}

data class Circle(
    override val area: Double,
    override val color: String
) : ColoredShape

// Exhaustive when
fun handle(state: DataState) = when (state) {
    is Loading -> println("Loading: ${state.progress}%")
    is Success -> println("Success: ${state.data}")
    is Error -> println("Error: ${state.error}")
    NetworkState.IDLE -> println("Idle")
    NetworkState.CONNECTING -> println("Connecting")
    // Compiler ensures all cases covered
}
```

---

### Q47. What are DSLs (Domain-Specific Languages) in Kotlin?

**Answer:**
DSLs use Kotlin features to create readable, domain-specific code.

```kotlin
// Lambda with receiver (distinct name from stdlib buildString)
fun buildText(action: StringBuilder.() -> Unit): String {
    val sb = StringBuilder()
    sb.action()
    return sb.toString()
}

val result = buildText {
    append("Hello")
    append(" ")
    append("World")
}

// HTML DSL example
class HTML {
    fun body(init: Body.() -> Unit) {
        Body().init()
    }
}

class Body {
    fun h1(text: String) {
        println("<h1>$text</h1>")
    }
}

fun html(init: HTML.() -> Unit): HTML {
    val html = HTML()
    html.init()
    return html
}

// Usage
html {
    body {
        h1("Title")
        h1("Subtitle")
    }
}

// Type-safe builders for configuration
class DatabaseConfig {
    var host: String = "localhost"
    var port: Int = 5432
    var username: String = ""
    var password: String = ""
}

fun database(init: DatabaseConfig.() -> Unit): DatabaseConfig {
    return DatabaseConfig().apply(init)
}

val config = database {
    host = "db.example.com"
    port = 3306
    username = "admin"
    password = "secret"
}

// Extension functions for DSL
@DslMarker
annotation class MyDslMarker

@MyDslMarker
class Router {
    private val routes = mutableMapOf<String, () -> Unit>()

    fun get(path: String, handler: () -> Unit) {
        routes[path] = handler
    }
}

fun router(init: Router.() -> Unit): Router {
    return Router().apply(init)
}

val myRouter = router {
    get("/users") { println("Get users") }
    get("/posts") { println("Get posts") }
}
```

---

### Q48. What is `tailrec` and tail recursion?

**Answer:**
`tailrec` optimizes tail-recursive functions into loops.

```kotlin
// Regular recursion (stack overflow risk)
fun factorial(n: Int): Long {
    require(n in 0..20) { "Expected n in 0..20" }
    return if (n <= 1) 1L
    else n * factorial(n - 1) // Not tail recursive
}

// Tail recursion (last operation is recursive call)
fun factorialTail(n: Int): Long {
    require(n in 0..20)
    tailrec fun loop(k: Int, acc: Long): Long =
        if (k <= 1) acc else loop(k - 1, k * acc)
    return loop(n, 1L)
}

// Compiled to loop:
fun factorialOptimized(n: Int): Long {
    require(n in 0..20)
    var n2 = n
    var acc2 = 1L
    while (true) {
        if (n2 <= 1) return acc2
        else {
            acc2 = n2 * acc2
            n2 = n2 - 1
        }
    }
}

// More examples
fun sum(n: Int): Long {
    require(n >= 0)
    tailrec fun loop(k: Int, acc: Long): Long =
        if (k == 0) acc else loop(k - 1, acc + k)
    return loop(n, 0L)
}

tailrec fun findElement(
    list: List<Int>,
    target: Int,
    index: Int = 0
): Int? {
    require(index >= 0)
    return when {
        index >= list.size -> null
        list[index] == target -> index
        else -> findElement(list, target, index + 1)
    }
}

// Requirements for tailrec:
// 1. Last operation must be recursive call
// 2. Cannot have try-catch around recursive call
// 3. The function must not be open for overriding.
// 4. Only for functions, not lambdas
```
