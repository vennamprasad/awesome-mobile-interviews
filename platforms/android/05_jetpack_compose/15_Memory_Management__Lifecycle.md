## **Memory Management & Composition Lifecycle**

### 46. What happens to composables when they leave composition?

**Answer:**
When a composable leaves the composition tree (e.g., an `if (show)` branch becomes `false` or a screen pops):
- The composition forgets values remembered at that location. A successfully remembered `RememberObserver` receives `onForgotten()` when forgotten. Other owners can still hold the same object.
- `LaunchedEffect` and scopes from `rememberCoroutineScope()` request cancellation when their call leaves composition. Child work must cooperate.
- `DisposableEffect` executes `onDispose { ... }`.
- Removing an `if` branch usually discards both `remember` and `rememberSaveable` values inside it. Hoist state above the branch or use a `SaveableStateHolder` with a stable key to restore a removed subtree.

```kotlin
@Composable
fun ConditionalContent(show: Boolean) {
    if (show) {
        var count by remember { mutableIntStateOf(0) }
        Button(onClick = { count++ }) { Text("Count: $count") }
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
Compose helps manage ownership. Code that retains listeners or launches independent jobs still needs explicit cleanup.

1. **Composition scopes.** `LaunchedEffect`, `produceState` and `rememberCoroutineScope` request cancellation of their own work on exit. Separately owned jobs, including ViewModel jobs, follow their own owner.
2. **Lifecycle-aware collection.** `collectAsStateWithLifecycle()` collects at `STARTED` or higher by default. Collection stops below that threshold and can restart. A shared producer may keep running.
3. **Listener cleanup.** Pair successful registration with `onDispose` inside `DisposableEffect`. For `RememberObserver`, `onForgotten` follows a successful `onRemembered`. An instance created during abandoned composition can receive `onAbandoned` without ever being remembered.
4. **Lifecycle events.** Use `LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { logResume() }` for an event callback. It cannot observe `ON_DESTROY`. For paired start and stop work use `LifecycleStartEffect` with `onStopOrDispose`.
5. **View interop.** In a Fragment, `DisposeOnViewTreeLifecycleDestroyed` ends the composition with its view lifecycle. Clear separately held view references too. See [13. Interoperability](./13_Interoperability.md).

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
2. **Recompose (zero or more times).** Changed parameters or observed state can cause re-execution. State reads deferred to layout or drawing can restart those phases independently.
3. **Leave Composition:** Removed from the Slot Table; effects are cancelled/disposed.

*(See [05. Side Effects](./05_Side_Effects.md) for the full comparison of `LaunchedEffect`, `DisposableEffect`, `SideEffect`, `produceState`, and `snapshotFlow`.)*
