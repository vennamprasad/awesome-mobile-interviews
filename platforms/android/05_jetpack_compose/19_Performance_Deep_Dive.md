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
Compose tracks **where** a `State` value is read, not just where it is declared! Reading rapidly changing scroll/animation state during Composition forces Composition + Layout + Draw on every frame. **Defer reads to Layout or Draw** using lambda modifiers:

```kotlin
// ❌ Reads `scrollState.value` in Composition -> recomposes on every scroll pixel
Box(Modifier.offset(y = scrollState.value.dp))

// ✅ Reads `scrollState.value` in Layout phase only -> skips Composition!
Box(Modifier.offset { IntOffset(x = 0, y = -scrollState.value) })

// ✅ Reads `animatedAlpha` in Draw phase only -> skips Composition AND Layout!
Box(Modifier.graphicsLayer { alpha = animatedAlpha })
```

---

### 61. Slot Table & Positional Memoization Internals

How does `remember` know which cached value belongs to which call site?
- Compose stores composition state in a flat array-backed **Slot Table** (using a **Gap Buffer** for fast localized inserts/deletes when `if`/`else` branches toggle).
- The Compose Compiler assigns each `@Composable` call site a **compile-time key** based on source location (plus runtime `key(...)` or Lazy `key = { it.id }` when items reorder in loops).
- If items in a loop lack explicit keys, positional memoization keys them by index—inserting an item at index `0` shifts every subsequent item's `remember` state!

---

### 62. Optimizing `LazyColumn` & `CompositionLocal` Resolution

```kotlin
@Composable
fun OptimizedList(items: List<Item>, onItemClick: (String) -> Unit) {
    LazyColumn(
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        items(
            items = items,
            key = { item -> item.id },         // Preserves item state & enables move animations
            contentType = { item -> item.type } // Reuses compositions across matching types
        ) { item ->
            ItemCard(item = item, onItemClick = onItemClick)
        }
    }
}

@Composable
fun ItemCard(item: Item, onItemClick: (String) -> Unit) {
    val formattedDate = remember(item.timestamp) { formatDate(item.timestamp) }
    // Always key remember on item.id if capturing item fields manually!
    val onClick = remember(item.id, onItemClick) { { onItemClick(item.id) } }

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

- **`CompositionLocal` performance:** Prefer `compositionLocalOf` for values that change (re-executes only readers) and `staticCompositionLocalOf` only for values that virtually never change (avoids tracking overhead, but changing it recomposes the entire `CompositionLocalProvider` subtree).

---

### 63. Compose Compiler Stability, Strong Skipping & Tracing

1. **Stability Inference & Strong Skipping Mode (Default in Kotlin 2.0.20+):**
   - Previously, standard `List<T>`, `Set<T>`, or `Map<K, V>` parameters were treated as **unstable**, forcing a composable to always recompose when its parent recomposed.
   - **Strong Skipping Mode** (enabled by default in Kotlin 2.0.20+) makes **all restartable composables skippable**: stable parameters are compared with `.equals()`, while unstable parameters (like `List<User>`) are compared with **instance identity (`===`)**, and lambdas with unstable captures are automatically memoized.
   - Use **`ImmutableList`** (`kotlinx-collections-immutable`) or **`@Immutable`** when you want structural equality (`equals()`) skipping even when a new list instance with identical items is passed, or `@NonSkippableComposable` to opt out.
2. **Compose Compiler Reports (Kotlin 2.0+ Gradle DSL):**
```kotlin
composeCompiler {
    reportsDestination = layout.buildDirectory.dir("compose_compiler")
    metricsDestination = layout.buildDirectory.dir("compose_compiler")
}
```
3. **Composition Tracing in Perfetto:** Add `androidx.compose.runtime:runtime-tracing` to record composable names directly in Perfetto system traces (whereas `LocalInspectionMode` simply tells composables they are running inside Android Studio Preview—it does **not** perform composition tracing).
4. **Baseline Profiles:** Ship a `baseline-prof.txt` (via Macrobenchmark `BaselineProfileRule`) so ART pre-compiles Compose runtime and critical startup paths ahead of time, drastically reducing first-frame jank.
