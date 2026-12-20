## **Memory Management & Composition Lifecycle**

### 46. What happens to composables when they leave composition?

**Answer:**
When a composable leaves the composition tree (e.g., an `if (show)` branch becomes `false` or a screen pops):
- All `remember`ed objects and `RememberObserver` instances are forgotten (`RememberObserver.onForgotten()` runs).
- `LaunchedEffect` and `rememberCoroutineScope()` coroutines are automatically cancelled.
- `DisposableEffect` executes `onDispose { ... }`.
- Ephemeral `remember` state is discarded unless persisted in `ViewModel` or `rememberSaveable`.

```kotlin
@Composable
fun ConditionalContent(show: Boolean) {
    if (show) {
        var count by remember { mutableIntStateOf(0) }

        DisposableEffect(Unit) {
            println("Entered composition")
            onDispose {
                println("Left composition - cleanup")
            }
        }
    }
}
```

---

### 47. How does Compose prevent memory leaks?

**Answer:**
Compose avoids leaks through **structured concurrency and explicit disposal**, not weak references:
1. **Automatic coroutine cancellation:** `LaunchedEffect`, `produceState`, and `rememberCoroutineScope()` cancel all child coroutines when leaving composition.
2. **Lifecycle-aware collection:** `collectAsStateWithLifecycle()` stops Flow collection in `ON_STOP` and cleans up observers when destroyed.
3. **`DisposableEffect` & `RememberObserver`:** Require deterministic teardown (`onDispose` / `onForgotten` / `onAbandoned`) for listeners, sensors, or ExoPlayer handles.
4. **Lifecycle events (`LifecycleEventEffect`):** `androidx.lifecycle.compose.LifecycleEventEffect(Lifecycle.Event.ON_RESUME)` handles lifecycle callbacks cleanly without manual `addObserver` boilerplate.
5. **View interop strategies:** Using `ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed` prevents `ComposeView` leaks in Fragments (see [13. Interoperability](./13_Interoperability.md)).

```kotlin
@Composable
fun LeakSafeComposable(someManager: SomeManager) {
    DisposableEffect(someManager) {
        val listener = SomeListener { /* handle event */ }
        someManager.addListener(listener)

        onDispose {
            someManager.removeListener(listener)
        }
    }
}
```

---

### 48. What is the lifecycle of a composable?

**Answer:**
A composable's lifecycle has three stages:
1. **Enter Composition:** Initial execution; slots are allocated in the Slot Table.
2. **Recompose (0 or more times):** Re-executed when snapshot `State` inputs read inside its scope change.
3. **Leave Composition:** Removed from the Slot Table; effects are cancelled/disposed.

*(See [05. Side Effects](./05_Side_Effects.md) for the full comparison of `LaunchedEffect`, `DisposableEffect`, `SideEffect`, `produceState`, and `snapshotFlow`.)*
