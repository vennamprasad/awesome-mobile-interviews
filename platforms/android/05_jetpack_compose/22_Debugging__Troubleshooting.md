## **Debugging & Troubleshooting**

### 71. Common Compose issues and solutions

**Answer:**

**Issue 1: Excessive Recomposition or Unkeyed `remember` in Loops**
```kotlin
// Problem: Remember without key captures the first item forever!
@Composable
fun BadList(items: List<Item>, onClick: (String) -> Unit) {
    items.forEach { item ->
        val cachedClick = remember { { onClick(item.id) } } // ❌ Bug: stale item.id!
        Button(onClick = cachedClick) { Text(item.title) }
    }
}

// Solution: Key `remember` explicitly (Strong Skipping does NOT rescue unkeyed `remember { ... }`;
// only omit `remember` completely and pass `{ onClick(item.id) }` directly if relying on Strong Skipping)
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
listState.value.add(4) // ❌ Same list reference; Compose sees no change

// Solution A: Use SnapshotStateList
val observableList = remember { mutableStateListOf(1, 2, 3) }
observableList.add(4) // ✅ Notifies readers

// Solution B: Replace with a new immutable list
var immutableList by remember { mutableStateOf(listOf(1, 2, 3)) }
immutableList = immutableList + 4 // ✅ New instance triggers recomposition
```

**Issue 3: `LaunchedEffect` Restarts Unexpectedly on Changing Keys**
`LaunchedEffect(Unit)` and `LaunchedEffect(true)` behave identically (both are constant keys that run once on enter). Bugs happen when you pass a **frequently changing key** (such as `query` in `LaunchedEffect(query) { snapshotFlow { query }... }` or an unstable object without proper `equals`), cancelling and restarting work on every recomposition.

**Issue 4: Ephemeral State Lost on Rotation or Process Death**
- Use `rememberSaveable` (instead of `remember`) for simple UI state that must survive rotation and process death.
- Use `ViewModel` + `SavedStateHandle` for screen data and recovery keys.

**Issue 5: Reading `.value` Directly on a `StateFlow` Instead of Collecting**
```kotlin
// Problem: Reading .value once does not subscribe Compose to future updates
@Composable
fun BadExample(viewModel: MyViewModel) {
    val value = viewModel.state.value // ❌ Never updates!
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

1. **Layout Inspector (`Tools -> Layout Inspector`):** Inspect the live semantic/layout tree, **recomposition vs skip counts**, modifier chains, and `CompositionLocal` values.
2. **Compose Compiler Metrics & Reports:** Inspect skippable/restartable groups and unstable classes (see [19. Performance Deep Dive — Q63](./19_Performance_Deep_Dive.md#63-compose-compiler-stability-strong-skipping--tracing)).
3. **Lightweight Recomposition Logging:** Use a non-snapshot `Ref` counter inside `SideEffect` (never mutate `MutableState` inside `SideEffect`—see [`LogCompositions` in 11. Performance Optimization](./11_Performance__Optimization.md#31-how-to-inspect-and-debug-recomposition-performance)).
4. **Perfetto Composition Tracing:** Include `androidx.compose.runtime:runtime-tracing` in debug/benchmark builds so Perfetto System Traces label exact `@Composable` functions during frame drops.

---

### 73. What are the trade-offs and limitations of Jetpack Compose?

**Answer:**
1. **Learning Curve & Mental Model:** Requires understanding declarative state hoisting, snapshot isolation, phase deferral, and side-effect scopes.
2. **First-Launch JIT / Compilation Overhead:** Without **Baseline Profiles**, initial cold frames can jitter while Compose runtime methods JIT-compile; shipping a Baseline Profile resolves this.
3. **Platform/Legacy View Gaps:** Specialized Views such as `WebView`, `MapView`, `SurfaceView`, and legacy custom XML widgets still require `AndroidView` wrappers.
4. **APK Footprint:** Adding Compose runtime/Material 3 adds binary overhead (mitigated significantly by **R8 full mode** shrinking).
5. **Incremental Migration:** Existing large XML codebases should adopt Compose screen-by-screen using `ComposeView` and `AndroidView` rather than attempting big-bang rewrites.
