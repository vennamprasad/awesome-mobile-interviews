## **Performance & Optimization (Practical Guide)**

> For Compose Compiler internals, the 3 Compose phases (Composition / Layout / Draw), Slot Table, Snapshot isolation, and Strong Skipping details, see [19. Performance Deep Dive](./19_Performance_Deep_Dive.md).

### 29. How to optimize recomposition in everyday UI code?

**Answer:**

1. **Narrow recomposition scopes & defer state reads:**
   `Column`, `Row`, and `Box` are `inline` functions—they do **not** create a separate recomposition scope! Instead, move frequently changing reads into a focused child composable or defer reads via a lambda (`() -> T`):
```kotlin
// ❌ Screen recomposes on every keystroke because `query` is read in Screen
@Composable
fun BadScreen() {
    var query by remember { mutableStateOf("") }
    Column {
        SearchBar(query = query, onQueryChange = { query = it })
        StaticBanner()
    }
}

// ✅ Isolate state inside a non-inline child OR defer reads via lambda
@Composable
fun GoodScreen() {
    Column {
        SearchHeader() // Owns `query` inside its own recomposition scope
        StaticBanner() // Never recomposes when `query` changes
    }
}

@Composable
private fun SearchHeader() {
    var query by remember { mutableStateOf("") }
    SearchBar(query = query, onQueryChange = { query = it })
}
```

2. **Remember expensive calculations & pass `key`s:**
```kotlin
@Composable
fun UserList(users: List<User>, query: String) {
    val filteredUsers = remember(users, query) {
        users.filter { it.name.contains(query, ignoreCase = true) }
    }
    LazyColumn {
        items(items = filteredUsers, key = { it.id }, contentType = { "user" }) { user ->
            // Key `remember` on `user.id` when Strong Skipping isn't active or for explicit caching
            val onClick = remember(user.id) { { openUser(user.id) } }
            UserRow(user = user, onClick = onClick)
        }
    }
}
```

3. **Use `derivedStateOf` only when inputs change faster than outputs** (e.g., `firstVisibleItemIndex > 0`).
4. **Defer animation/scroll reads to Layout or Draw phases** (`Modifier.offset { ... }`, `Modifier.graphicsLayer { ... }`).

---

### 30. What are `@Stable`, `@Immutable`, and Strong Skipping Mode?

**Answer:**
- **`@Immutable`:** Promises that all public properties will never change after construction (e.g., data classes with `val` primitives or `ImmutableList`).
- **`@Stable`:** Promises that either the type is immutable or Compose will be notified whenever public properties change (e.g., a state holder backed by `mutableStateOf`), and `equals()` is consistent.
- **Strong Skipping Mode (Default since Kotlin 2.0.20+):** Previously, passing an unstable type like standard `List<User>` made a composable *unskippable*. With Strong Skipping enabled, **all restartable composables become skippable** (unstable parameters are compared by instance identity `===`, stable parameters by `.equals()`), and lambdas with unstable captures are automatically memoized by the compiler. Still prefer `ImmutableList` or `@Immutable` when structural equality (`equals`) matters across new list instances!

---

### 31. How to inspect and debug recomposition performance?

**Answer:**

1. **Android Studio Layout Inspector:** Enable **Show Recomposition Counts** (`Tools -> Layout Inspector`) to visually spot hot recomposing nodes and skipped counts.
2. **Compose Compiler Reports & Metrics (Kotlin 2.0+ DSL):**
```kotlin
// module build.gradle.kts (with plugin `org.jetbrains.kotlin.plugin.compose`)
composeCompiler {
    reportsDestination = layout.buildDirectory.dir("compose_compiler")
    metricsDestination = layout.buildDirectory.dir("compose_compiler")
}
```
3. **Safe Recomposition Counter (Never mutate `MutableState` inside `SideEffect`!):**
```kotlin
private class Ref(var value: Int)

@Composable
fun LogCompositions(tag: String) {
    val count = remember { Ref(0) }
    SideEffect {
        count.value++
        Log.d("Recomposition", "$tag recomposed ${count.value} times")
    }
}
```
*(Mutating `mutableStateOf(0)` inside `SideEffect` if read anywhere in composition causes an infinite recomposition loop; using a plain non-snapshot `Ref` avoids invalidation.)*
