# ⚡ Kotlin Cheatsheet
> **Quick Reference for Android Developers**
> Read the blocks as independent Kotlin/JVM excerpts. Place executable statements inside a function. Examples use illustrative app types and variables where the focus is syntax.

![Kotlin](https://img.shields.io/badge/Language-Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![Cheatsheet](https://img.shields.io/badge/Type-Cheatsheet-blue?style=for-the-badge)

---

## First Kotlin program
```kotlin
fun main() {
    println("Hello world")
}
```

## Comments
```kotlin
// This is an end-of-line comment

/* This is a block comment
   on multiple lines. */

/* The comment starts here
/* contains a nested comment */
and ends here. */

/**
 * KDoc
 * Calculates the sum of two integers.
 *
 * @param a The first integer to add.
 * @param b The second integer to add.
 * @return The sum of the two integers.
 */
fun sum(a: Int, b: Int): Int {
    return a + b
}
```

## Data types
```kotlin
val booleanVar: Boolean = true
val byteVar: Byte = 127
val shortVar: Short = 32767
val intVar: Int = 2147483647
val longVar: Long = 9223372036854775807L
val floatVar: Float = 3.14f
val doubleVar: Double = 3.14159265358979323846
val charVar: Char = 'A'
val stringVar: String = "Hello, world!"
```

## Mutability
```kotlin
var mutableString: String = "Adam"
val immutableString: String = "Adam"
val inferredString = "Adam"
```

## Numbers
```kotlin
val intNum = 10
val doubleNum = 10.0
val longNum = 10L
val floatNum = 10.0F
```

## Static Fields
```kotlin
class Person {
    companion object {
        const val NAME_KEY = "name_key"
    }
}

val key = Person.NAME_KEY
```

## Strings
```kotlin
val name = "Adam"
val greeting = "Hello, " + name
val greetingTemplate = "Hello, $name"
val interpolated = "Hello, ${name.uppercase()}"
```

## Booleans
```kotlin
val trueBoolean = true
val falseBoolean = false
val andCondition = trueBoolean && falseBoolean
val orCondition = trueBoolean || falseBoolean
```

## Ranges
```kotlin
for(i in 0..3) {
    print(i)
}

for(i in 0 until 3) {
    print(i)
}

for(i in 2..8 step 2) {
    print(i)
}

for (i in 3 downTo 0) {
    print(i)
}

for (c in 'a'..'d') {
    print(c)
}
```

## Null Safety

### Nullable properties
```kotlin
// val cannotBeNull: String = null // Compile error
val canBeNull: String? = null // Valid

// val cannotBeNullInt: Int = null // Compile error
val canBeNullInt: Int? = null // Valid
```

### Safe Operator
```kotlin
val nullableStringLength: Int? = nullableString?.length
val nullableDepartmentHead: String? = person?.department?.head?.name
```

### Checking for null
```kotlin
val name: String? = "Adam"

if (name != null && name.length > 0) {
    print("String length is ${name.length}")
} else {
    print("String is empty.")
}
```

### Elvis Operator
```kotlin
val nonNullStringLength: Int = nullableString?.length ?: 0
val nonNullDepartmentHead: String = person?.department?.head?.name ?: ""
val departmentHeadOrEmpty: String = person?.department?.head?.name.orEmpty()
```

### Safe Casts
```kotlin
// Will not throw ClassCastException
val nullableCar: Car? = (input as? Car)
```

## Collections

### Creation
```kotlin
val numArray = arrayOf(1, 2, 3)
val numList = listOf(1, 2, 3)
val mutableNumList = mutableListOf(1, 2, 3)
```

### Accessing
```kotlin
val firstItem = numList[0]
val firstViaFn = numList.first()
val firstOrNull = numList.firstOrNull()
```

### Iterating
```kotlin
for (item in myList) {
    print(item)
}

myList.forEach {
    print(it)
}

myList.forEachIndexed { index, item ->
    print("Item at $index is: $item")
}
```

### Maps
```kotlin
val faceCards = mutableMapOf("Jack" to 11, "Queen" to 12, "King" to 13)
val jackValue = faceCards["Jack"] // 11
faceCards["Ace"] = 1
```

### Mutability
```kotlin
val readOnlyList = listOf(1, 2, 3)
val mutableList = readOnlyList.toMutableList()

val readOnlyMap = mapOf("Jack" to 11, "Queen" to 12, "King" to 13)
val mutableMap = readOnlyMap.toMutableMap()
```

### Filtering & Searching
```kotlin
val evenNumbers = numList.filter { it % 2 == 0 }
val containsEven = numList.any { it % 2 == 0 }
val containsNoEvens = numList.none { it % 2 == 0 }
val allOdd = numList.all { it % 2 != 0 } // Works for negative odd numbers too
val firstEvenNumber: Int = numList.first { it % 2 == 0 }
val firstEvenOrNull: Int? = numList.firstOrNull { it % 2 == 0 }
val fullMenu = objList.map { "${it.name} - $${it.detail}" }
```

## Functions

### Parameters & Return Types
```kotlin
data class Person(val name: String)

fun printName() {
    print("Adam")
}

fun printName(person: Person) {
    print(person.name)
}

fun getGreeting(person: Person): String {
    return "Hello, ${person.name}"
}

// Alternative bodies for the same signature. Choose one definition.
// fun getGreeting(person: Person): String = "Hello, ${person.name}"
// fun getGreeting(person: Person) = "Hello, ${person.name}"
```

### Default Parameters
```kotlin
fun getGreeting(person: Person, intro: String = "Hello,"): String {
    return "$intro ${person.name}"
}

// Returns "Hello, Adam"
val hello = getGreeting(Person("Adam"))

// Returns "Welcome, Adam"
val welcome = getGreeting(Person("Adam"), "Welcome,")
```

### Named Parameters
```kotlin
class Person(var name: String = "", var age: Int = 0)

// All valid
val pDefault = Person()
val pPositional = Person("Adam", 100)
val pNamed = Person(name = "Adam", age = 100)
val pAgeOnly = Person(age = 100)
val pReordered = Person(age = 100, name = "Adam")
```

### Higher Order Functions
```kotlin
fun calculate(x: Int, y: Int, operation: (Int, Int) -> Int): Int {
    return operation(x, y)
}

fun sum(x: Int, y: Int) = x + y
```

### Lambda Expressions
```kotlin
val sum = { a: Int, b: Int -> a + b }

val square: (Int) -> Int = { it * it }
```

### Static Functions (Companion Object)
```kotlin
class Label private constructor(val text: String) {
    companion object {
        @JvmStatic // Also generate a static method on Label for Java callers.
        fun create(text: String): Label = Label(text)
    }
}

val label = Label.create("Welcome")
```

### Extension Functions
```kotlin
fun Int.timesTwo(): Int {
    return this * 2
}

val four = 2.timesTwo()
```

### Variable number of arguments (varargs)
```kotlin
// Varargs allows passing variable number of arguments
fun printNumbers(vararg numbers: Int) {
    for (number in numbers) {
        println(number)
    }
}

fun main() {
    printNumbers(1, 2, 3) // prints 1, 2, 3
    printNumbers(4, 5, 6, 7, 8) // prints 4, 5, 6, 7, 8
}
```

### Infix notation
```kotlin
// Infix allows calling functions without parentheses/dots
infix fun Int.times(str: String) = str.repeat(this)

fun main() {
    val str = 5 times "Hello "
    println(str) // Output: "Hello Hello Hello Hello Hello "
}
```

## Scope Functions

### let
```kotlin
// 'let' takes object as argument, returns lambda result
val message: String? = "Hello"
message?.let {
    print(it.uppercase()) // Output: "HELLO"
}
```

### run
```kotlin
// 'run' takes object as context, returns lambda result
val message: String? = "Hello"
message?.run {
    print(this.uppercase()) // Output: "HELLO"
}
```

### with
```kotlin
// 'with' allows concise access to members
val person = Person("Ali", 24)
val message = with(person) {
    "My name is $name and I'm $age years old."
}
```

### apply
```kotlin
// 'apply' configures object, returns object itself
val person = Person("Ali", 24)
person.apply {
    name = "Ali"
    age = 24
}
```

### also
```kotlin
// 'also' performs side effects, returns object itself
val message: String? = "Hello"
message?.also {
    print(it.uppercase()) // Output: "HELLO"
}
```

## Classes

### Primary Constructor
```kotlin
class Person(val name: String, val age: Int)
val adam = Person("Adam", 100)
```

### Secondary Constructors
```kotlin
class Person(val name: String) {
    private var age: Int? = null

    constructor(name: String, age: Int) : this(name) {
        this.age = age
    }
}

// Alternative preserving private storage without redeclaring Person.
class PersonWithDefaults(val name: String, private val age: Int? = null)
```

### Inheritance & Implementation
```kotlin
open class Vehicle
class Car : Vehicle()

interface Runner {
    fun run()
}

class Machine : Runner {
    override fun run() {
        // ...
    }
}
```

## Control Flow

### If Statements
```kotlin
if (someBoolean) {
    doThing()
} else {
    doOtherThing()
}
```

### For Loops
```kotlin
for (i in 0..10) { } // 0..10 (inclusive)
for (i in 0 until 10) { } // 0..9 (half-open; or `0..<10` in Kotlin 1.9+)
(0..10).forEach { }
for (i in 0 until 10 step 2) { } // 0, 2, 4, 6, 8
```

### When Statements
```kotlin
enum class Direction { NORTH, SOUTH, EAST, WEST }

when (direction) {
    Direction.NORTH -> {
        print("North")
    }
    Direction.SOUTH -> print("South")
    Direction.EAST, Direction.WEST -> print("East or West")
}
```

### While Loops
```kotlin
while (x > 0) {
    x--
}

do {
    x--
} while (x > 0)
```

## Destructuring Declarations

### Objects & Lists
```kotlin
data class Entry(val name: String, val age: Int)
val person = Entry("Adam", 100)
val (name, age) = person

val pair = Pair(1, 2)
val (first, second) = pair

val coordinates = arrayOf(1, 2, 3)
val (x, y, z) = coordinates
```

### ComponentN Functions
```kotlin
class Person(val name: String, val age: Int) {
    operator fun component1(): String {
        return name
    }

    operator fun component2(): Int {
        return age
    }
}
```

### Visibility Modifiers in Kotlin

Kotlin provides four visibility modifiers:

| Modifier   | Description                                                                 | Scope                                  |
|------------|-----------------------------------------------------------------------------|----------------------------------------|
| `public`   | Visible everywhere (default if not specified).                              | Any code can access                    |
| `internal` | Visible within the same module.                                             | Same module                            |
| `protected`| Visible to the class and its subclasses.                                    | Subclasses only (not top-level)        |
| `private`  | Visible only within the file or class where it is declared.                 | Same file or class                     |

#### Example

```kotlin
class Example {
    private val privateValue = 1
    protected val protectedValue = 2
    internal val internalValue = 3
    public val publicValue = 4 // 'public' is the default
}
```
