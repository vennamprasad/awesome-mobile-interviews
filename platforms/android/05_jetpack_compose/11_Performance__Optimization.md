## **Performance & Optimization (Practical Guide)**

> For Compose Compiler internals, the 3 Compose phases (Composition / Layout / Draw), Slot Table, Snapshot isolation, and Strong Skipping details, see [19. Performance Deep Dive](./19_Performance_Deep_Dive.md).

### 29. How to optimize recomposition in everyday UI code?

**Answer:**

1. **Narrow recomposition scopes & defer state reads:**
   Inline layouts such as `Column` do not isolate reads in their content. Move fast-changing state into a restartable child, or pass a lambda and invoke it in a narrower scope or later phase. Here `SearchBar` takes a query and an edit callback, and `StaticBanner` is independent of that query.
```kotlin
// Reading query here invalidates BadScreen when the value changes.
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
        StaticBanner() // Editing SearchHeader does not invalidate this caller.
    }
}

@Composable
private fun SearchHeader() {
    var query by remember { mutableStateOf("") }
    SearchBar(query = query, onQueryChange = { query = it })
}
```

2. **Remember expensive calculations & pass `key`s:**
   This excerpt assumes immutable snapshots of users with unique String IDs and a `UserRow` that accepts an item and a click callback. Replace the list when a name changes. Mutating a list in place can leave `remember(users, query)` with a stale result.

```kotlin
@Composable
fun UserList(
    users: List<User>,
    query: String,
    onUserClick: (String) -> Unit
) {
    val filteredUsers = remember(users, query) {
        users.filter { it.name.contains(query, ignoreCase = true) }
    }
    LazyColumn {
        items(items = filteredUsers, key = { it.id }, contentType = { "user" }) { user ->
            // Include `onUserClick` in remember keys, or omit manual remember under Strong Skipping
            val onClick = remember(user.id, onUserClick) { { onUserClick(user.id) } }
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
- **`@Immutable`** promises that publicly observable values never change after construction. A `val` pointing to a mutable list does not establish immutability. The compiler trusts this promise.
- **`@Stable`** requires consistent equality for the same pair of instances, notification to composition when public properties change, and stable types for all public properties. A state holder can meet these requirements using snapshot state.
- **Strong skipping** is enabled by default from Kotlin 2.0.20. Restartable composables become eligible for skipping unless opted out with `@NonSkippableComposable`. Unstable parameters use identity (`===`) and stable parameters use equality (`equals`). The compiler also memoizes lambdas inside composables by default. Use immutable data with meaningful equality when comparing snapshots. An annotation alone changes neither the data nor its equality implementation.

---

### 31. How to inspect and debug recomposition performance?

**Answer:**

1. **Layout Inspector** shows recomposition and skip counts. Use them to identify candidates for profiling. Counts alone do not measure frame time.
2. **Compose Compiler Reports & Metrics:** Configure `reportsDestination` / `metricsDestination` in `composeCompiler { ... }` (see [19. Performance Deep Dive — Q63](./19_Performance_Deep_Dive.md#63-compose-compiler-stability-strong-skipping--tracing)).
3. **Count successful executions at a call site.** Place this helper directly in the scope being investigated. Opt it out of skipping so an unchanged tag does not hide executions of that scope.
```kotlin
import android.util.Log
import androidx.compose.runtime.Composable
import androidx.compose.runtime.NonSkippableComposable
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.remember

private class Ref(var value: Int)

@Composable
@NonSkippableComposable
fun LogCompositions(tag: String) {
    val count = remember(tag) { Ref(0) }
    SideEffect {
        count.value++
        Log.d("Composition", "$tag applied ${count.value} times")
    }
}
```
This counts the initial application and later successful applications that execute this call. It resets when the tag changes or the call leaves composition. A snapshot write can create a loop if each application changes state that invalidates this scope again. The plain counter avoids that dependency.
