## ✅ Overview

**Jetpack Compose** is Android’s declarative UI toolkit. Kotlin functions describe the UI for a given state. Compose can re-run these functions and skip eligible calls whose inputs are unchanged.

### **Why Compose?**
- **Declarative UI** expresses the screen as a function of observable state. Keep a single source of truth and expose changes through observable holders.
- **Interoperable:** Integrates incrementally with XML Views via `ComposeView` and `AndroidView`.
- **Kotlin-First:** Leverages Coroutines, Kotlin 2.0+ Compose Compiler optimizations, and Material 3 design tokens.

### **Sample Component**

```kotlin
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier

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
