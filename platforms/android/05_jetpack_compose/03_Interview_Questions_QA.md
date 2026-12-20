## 🧩 Interview Questions (Q&A)

### 1. What is Jetpack Compose?

**Answer:**
Jetpack Compose is Android’s declarative UI toolkit. Both XML layouts and Compose can describe a UI hierarchy. With Compose, Kotlin functions describe how that hierarchy depends on state.

**Key Benefits:**
- **Less Code:** No XML, no boilerplates (Adapters, ViewHolders).
- **Intuitive:** Single language (Kotlin) for Logic and UI.
- **Accelerated Development:** Live Preview and Interactive Mode in Android Studio.
- **Powerful:** Built-in support for Material Design, Dark Theme, and Animations.

---

### 2. What is a @Composable function?

**Answer:**
`@Composable` marks a function that runs in a composition context. It can emit UI, provide a value or manage an effect.

*   **Idempotent:** Should produce the same result for the same inputs.
*   **Side-effect free:** Should not modify global state or perform I/O directly (use Side Effect APIs instead).
*   **Restart scopes** let Compose re-execute parts of the composition. Some composables run as part of a caller’s scope.

```kotlin
@Composable
fun Greeting(name: String) {
    Text(
        text = "Hello, $name!",
        style = MaterialTheme.typography.bodyLarge
    )
}
```

---

**Important Rules:**
- Must be called from another `@Composable` function or composition context.
- UI-emitting composables return `Unit` by convention (note: `@Composable` functions *can* return values—like `remember`, `produceState`, `animateDpAsState`, or `stringResource`—though non-`Unit` composables are not restartable or skippable).
- Can be called conditionally or in loops, and may execute in any order or concurrently.

---

### 3. What is State in Compose?

**Answer:**
State is a value that can change over time. A change to observable snapshot state read during composition can schedule recomposition of its readers. Reads confined to layout or drawing can restart just that phase. Mutating a plain list in place does not notify Compose.

```kotlin
@Composable
fun Counter() {
    var count by remember { mutableStateOf(0) }

    Column {
        Text("Count: $count")
        Button(onClick = { count++ }) {
            Text("Increment")
        }
    }
}
```

**State Types:**
- `mutableStateOf()` - Basic Compose snapshot observable state
- `StateFlow` - Recommended for ViewModels (collected via `collectAsStateWithLifecycle()`)
- `LiveData` - Legacy support (via `observeAsState()`)
- `MutableState<T>` - Generic state holder interface

---

### 4. What is the difference between `remember` and `rememberSaveable`?

**Answer:**

| Feature | remember | rememberSaveable |
|---------|----------|------------------|
| **Survives recomposition** | While the same call remains in composition with unchanged keys | While the call remains with unchanged inputs |
| **Survives Activity recreation** | No | When saved state is restored |
| **Survives system process death** | No | Only if Android restores the task and its saved state |
| **Storage** | In memory | Small Bundle-compatible values save automatically. Use a `Saver` to convert other values to a saveable representation. |

```kotlin
@Composable
fun Example() {
    // Resets if the Activity is recreated.
    var tempCount by remember { mutableStateOf(0) }

    // Restored when Android restores this screen’s saved state.
    var savedCount by rememberSaveable { mutableStateOf(0) }
}
```

---

### 5. What is Recomposition?

**Answer:**
Recomposition re-executes invalidated composition scopes. A scope can include several calls, and Compose may skip eligible children with unchanged inputs.

**Recomposition Principles:**
- Observable state changes can invalidate the composition scopes that read them.
- Can occur in any order
- Can be skipped if inputs haven't changed
- Should be side-effect free

```kotlin
@Composable
fun RecompositionExample() {
    var count by remember { mutableStateOf(0) }

    Column {
        // Recomposes when `count` changes
        Text("Count: $count")

        // Eligible for skipping if its inputs and dependencies stay unchanged.
        Text("Static text")
        Button(onClick = { count++ }) { Text("Increment") }
    }
}
```
