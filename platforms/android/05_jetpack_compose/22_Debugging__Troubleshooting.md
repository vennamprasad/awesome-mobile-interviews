## **Debugging & Troubleshooting**

### 71. Common Compose issues and solutions

**Answer:**

**Issue 1: Excessive Recomposition or Unkeyed `remember` in Loops**
```kotlin
// Each position retains its original item and callback until forgotten.
@Composable
fun BadList(items: List<Item>, onClick: (String) -> Unit) {
    items.forEach { item ->
        val cachedClick = remember { { onClick(item.id) } } // ❌ Bug: stale item.id!
        Button(onClick = cachedClick) { Text(item.title) }
    }
}

// Pass { onClick(item.id) } directly, or key an explicit cache on both inputs.
// Use key(item.id) around the row if other remembered state must move with it.
@Composable
fun GoodList(items: List<Item>, onClick: (String) -> Unit) {
    items.forEach { item ->
        val cachedClick = remember(item.id, onClick) { { onClick(item.id) } }
        Button(onClick = cachedClick) { Text(item.title) }
    }
}
```

**Issue 2: Mutating a Standard Collection Inside `mutableStateOf`**
```kotlin
// Problem: Mutating a regular MutableList does not notify Compose Snapshot!
val listState = remember { mutableStateOf(mutableListOf(1, 2, 3)) }
Button(onClick = { listState.value.add(4) }) { Text("Add (unobserved)") }

// Solution A: Use SnapshotStateList
val observableList = remember { mutableStateListOf(1, 2, 3) }
Button(onClick = { observableList.add(4) }) { Text("Add to snapshot list") }

// Solution B: Replace a read-only list with a different value in an event
var values by remember { mutableStateOf(listOf(1, 2, 3)) }
Button(onClick = { values = values + 4 }) { Text("Append") }
```

**Issue 3: `LaunchedEffect` Restarts Unexpectedly on Changing Keys**
`LaunchedEffect(Unit)` and `LaunchedEffect(true)` each launch once per entry into composition. `LaunchedEffect(query)` cancels and relaunches when the key compares unequal. Use it for work tied to a particular query. For a continuing stream, read observable state inside `snapshotFlow` with a stable effect key. Capturing a plain `String` parameter inside that block cannot subscribe to subsequent edits.

**Issue 4: Ephemeral State Lost on Rotation or Process Death**
- Use `rememberSaveable` for small values when the host can restore instance state.
- Keep screen state in a ViewModel and small recovery keys in `SavedStateHandle`. Persist data that must survive task removal.

**Issue 5: Reading `.value` Directly on a `StateFlow` Instead of Collecting**
```kotlin
// Problem: Reading .value once does not subscribe Compose to future updates
@Composable
fun BadExample(viewModel: MyViewModel) {
    val value = viewModel.state.value // No subscription. An unrelated recomposition may refresh it.
    Text(value)
}

// Solution: Collect lifecycle-aware State
@Composable
fun GoodExample(viewModel: MyViewModel) {
    val value by viewModel.state.collectAsStateWithLifecycle()
    Text(value)
}
```

---

### 72. How to debug Compose with Android Studio & Perfetto?

**Answer:**

1. **Layout Inspector** — Run the app, open Running Devices and toggle Layout Inspector. Inspect the hierarchy and reset recomposition and skip counts before reproducing the interaction.
2. **Compose Compiler Metrics & Reports:** Inspect skippable/restartable groups and unstable classes (see [19. Performance Deep Dive — Q63](./19_Performance_Deep_Dive.md#63-compose-compiler-stability-strong-skipping--tracing)).
3. **Lightweight composition logging** — Use a plain counter inside `SideEffect`. The [lesson 11 helper](./11_Performance__Optimization.md#31-how-to-inspect-and-debug-recomposition-performance) counts successful applications at its call site, including the first one.
4. **Perfetto composition tracing** — Add `androidx.compose.runtime:runtime-tracing` to the traced variant. Inspect composable calls alongside slow frames in a system trace. Use a profileable, non-debuggable build for performance measurements.

---

### 73. What are the trade-offs and limitations of Jetpack Compose?

**Answer:**
1. **Learning Curve & Mental Model:** Requires understanding declarative state hoisting, snapshot isolation, phase deferral, and side-effect scopes.
2. **Startup costs** — Baseline Profiles let ART precompile covered paths. Measure cold startup and frame timing separately because work such as blocking I/O can still delay frames.
3. **View interoperability** — Host an existing custom View with `AndroidView` or inflate a small XML layout with `AndroidViewBinding`.
4. **APK footprint** — Compose dependencies can increase size. Enable code and resource shrinking and compare optimized release artifacts.
5. **Incremental Migration:** Existing large XML codebases should adopt Compose screen-by-screen using `ComposeView` and `AndroidView` rather than attempting big-bang rewrites.
