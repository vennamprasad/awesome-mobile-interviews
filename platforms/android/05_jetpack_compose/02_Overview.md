## ✅ Overview

**Jetpack Compose** is Android's modern declarative UI toolkit. Instead of inflating XML view hierarchies and mutating widgets manually, you describe what the UI should look like for a given state—and Compose updates only what changed.

### **Why Compose?**
- **Declarative:** Describe UI as a function of state (`UI = f(state)`); eliminates manual view state synchronization bugs.
- **Interoperable:** Integrates incrementally with XML Views via `ComposeView` and `AndroidView`.
- **Kotlin-First:** Leverages Coroutines, Kotlin 2.0+ Compose Compiler optimizations, and Material 3 design tokens.

### **Sample Component**

```kotlin
@Composable
fun WelcomeScreen(modifier: Modifier = Modifier) {
    var show by rememberSaveable { mutableStateOf(true) }

    Column(
        modifier = modifier,
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        AnimatedVisibility(visible = show) {
            Text(text = "Hello Compose!", style = MaterialTheme.typography.titleLarge)
        }
        Button(onClick = { show = !show }) {
            Text("Toggle")
        }
    }
}
```
