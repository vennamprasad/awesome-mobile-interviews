## **Performance Deep Dive: Phases, Slot Table, Compiler & Strong Skipping**

> For practical everyday optimization tips, see [11. Performance & Optimization](./11_Performance__Optimization.md).

### 60. The 3 Jetpack Compose Phases & Deferring State Reads

Every frame in Jetpack Compose runs up to **three phases**:
1. **Composition:** Executes `@Composable` functions and builds/updates the tree of `LayoutNode`s (*what* UI to show).
2. **Layout:** Runs measurement (`measure`) and placement (`placeRelative`) to compute sizes and `(x, y)` coordinates (*where* UI goes).
3. **Drawing:** Renders pixels onto the `Canvas` (*what* pixels are drawn).

```mermaid
flowchart LR
    C["1. Composition<br/>What UI to show"] --> L["2. Layout<br/>Measure & Place"]
    L --> D["3. Drawing<br/>Canvas pixels"]
```

**State Reads Across Phases (Critical Optimization):**
Compose tracks the phase in which state is read. Reading scroll state during composition can invalidate that scope. Later phases run as needed. Read in placement or in a graphics layer when only position or appearance changes. The following are alternative snippets inside a composable with a `ScrollState` and an `animatedAlpha: State<Float>`.

```kotlin
// Reads the scroll value during composition. ScrollState.value is in pixels.
val yDp = with(LocalDensity.current) { (-scrollState.value).toDp() }
Box(Modifier.offset(y = yDp))

// Equivalent displacement. The state read occurs during placement.
Box(Modifier.offset { IntOffset(0, -scrollState.value) })

// A layer-only change can update without recomposition or relayout.
Box(Modifier.graphicsLayer { alpha = animatedAlpha.value })
```

---

### 61. Slot Table & Positional Memoization Internals

How does `remember` know which cached value belongs to which call site?
- Compose associates remembered values with positions in the composition. The runtime design document describes a slot table with array-backed gap buffers. The representation can change across versions.
- Call site and execution order distinguish repeated calls. Use `key(item.id)` or a lazy list’s `key` parameter to associate state with stable item identity.
- Inserting at the start of an unkeyed loop can give the new first item the previous first item’s remembered state.

---

### 62. Optimizing `LazyColumn` & `CompositionLocal` Resolution

This excerpt assumes immutable item snapshots with unique String IDs and a pure `formatDate` function that depends only on the timestamp. If formatting also depends on the locale or time zone, pass those values explicitly and include them in the cache keys.

```kotlin
@Composable
fun OptimizedList(items: List<Item>, onItemClick: (String) -> Unit) {
    LazyColumn(
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        items(
            items = items,
            key = { item -> item.id },          // Identity across moves
            contentType = { item -> item.type } // Compatible compositions may be reused
        ) { item ->
            ItemCard(item = item, onItemClick = onItemClick)
        }
    }
}

@Composable
fun ItemCard(item: Item, onItemClick: (String) -> Unit) {
    val formattedDate = remember(item.timestamp) { formatDate(item.timestamp) }
    val id = item.id
    val onClick = remember(id, onItemClick) { { onItemClick(id) } }

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(item.title)
            Text(formattedDate)
        }
    }
}
```

- **CompositionLocal performance.** `compositionLocalOf` tracks reads and invalidates readers when its value changes. `staticCompositionLocalOf` skips read tracking and invalidates the provider’s content on change. Use it for values that rarely change.

---

### 63. Compose Compiler Stability, Strong Skipping & Tracing

1. **Stability Inference & Strong Skipping Mode (Default in Kotlin 2.0.20+):**
   - Standard collections generally infer as unstable. Without strong skipping, unstable required parameters normally prevent skipping.
   - With strong skipping, restartable composables are eligible for skipping by default. Stable inputs use equality and unstable inputs use identity. Use `@NonSkippableComposable` to opt out.
   - Prefer genuinely immutable snapshots. `@Immutable` promises immutability to the compiler and does not implement `equals`. See [question 30](./11_Performance__Optimization.md#30-what-are-stable-immutable-and-strong-skipping-mode).
2. **Compose Compiler Reports (Kotlin 2.0+ Gradle DSL):**
```kotlin
composeCompiler {
    reportsDestination = layout.buildDirectory.dir("compose_compiler")
    metricsDestination = layout.buildDirectory.dir("compose_compiler")
}
```
3. **Composition tracing.** With compatible tooling, add `androidx.compose.runtime:runtime-tracing` to include composition events in a system trace. Capture performance traces from a profileable, non-debuggable build. `LocalInspectionMode` is unrelated to tracing.
4. **Baseline Profiles.** Generate and package a profile for representative user journeys so ART can precompile selected methods and classes. Measure startup and scrolling on representative devices to determine the benefit.
