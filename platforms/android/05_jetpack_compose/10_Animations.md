## **Animations**

### 26. How to animate values and layout size changes in Compose?

**Answer:**
Use **`animate*AsState`** for fire-and-forget property animations, **`Modifier.animateContentSize()`** for smooth container size transitions, and **`Modifier.graphicsLayer { ... }`** when animating scale, rotation, alpha, or translation to **skip Composition and Layout passes** (Draw-phase only!).

```kotlin
@Composable
fun AnimatedBox() {
    var expanded by remember { mutableStateOf(false) }

    val scale by animateFloatAsState(
        targetValue = if (expanded) 1.5f else 1.0f,
        animationSpec = spring(
            dampingRatio = Spring.DampingRatioMediumBouncy,
            stiffness = Spring.StiffnessLow
        ),
        label = "box_scale"
    )

    Box(
        modifier = Modifier
            .size(100.dp)
            .graphicsLayer {
                scaleX = scale
                scaleY = scale
            }
            .background(MaterialTheme.colorScheme.primary)
            .clickable { expanded = !expanded }
    )
}

@Composable
fun ExpandableCard(expanded: Boolean, text: String) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .animateContentSize() // Smoothly animates height changes
            .padding(16.dp)
    ) {
        Text(
            text = text,
            maxLines = if (expanded) Int.MAX_VALUE else 2
        )
    }
}
```

**Other Key Animation APIs:**
- **`Animatable`:** Coroutine-driven imperative animation (useful for gesture flings and sequential/parallel animations).
- **`rememberInfiniteTransition`:** Continuous looping animations (loading pulses, shimmer).

---

### 27. What are `AnimatedVisibility` and `AnimatedContent`?

**Answer:**
- **`AnimatedVisibility`:** Animates a single subtree entering/exiting composition (`fadeIn`, `slideInVertically`, `expandVertically`, etc.).
- **`AnimatedContent`:** Animates transitions when **swapping between different states/composables** (e.g., `Loading` -> `Success`, step wizards, animated counters).

```kotlin
@Composable
fun AnimatedVisibilityDemo() {
    var visible by remember { mutableStateOf(false) }

    Column {
        Button(onClick = { visible = !visible }) {
            Text("Toggle")
        }

        AnimatedVisibility(
            visible = visible,
            enter = fadeIn() + slideInVertically(),
            exit = fadeOut() + slideOutVertically()
        ) {
            Text("I'm animated!")
        }
    }
}

@Composable
fun CounterTransition(count: Int) {
    AnimatedContent(targetState = count, label = "counter") { targetCount ->
        Text(text = "Count: $targetCount")
    }
}
```

---

### 28. How to coordinate multiple animations and Shared Element Transitions?

**Answer:**
- **`updateTransition`:** Coordinates multiple animated properties driven by a single target state.
- **`SharedTransitionLayout` (Compose Animation 1.7+):** Animates shared UI elements (`Modifier.sharedElement(...)`, `Modifier.sharedBounds(...)`) seamlessly across `AnimatedContent` or Navigation Compose destinations!

```kotlin
@Composable
fun MultiPropertyAnimation() {
    var selected by remember { mutableStateOf(false) }
    val transition = updateTransition(selected, label = "selected")

    val elevation by transition.animateDp(label = "elevation") { isSelected ->
        if (isSelected) 12.dp else 2.dp
    }

    val color by transition.animateColor(label = "color") { isSelected ->
        if (isSelected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.surfaceVariant
    }

    Surface(
        shadowElevation = elevation,
        color = color,
        modifier = Modifier
            .size(120.dp)
            .clickable { selected = !selected }
    ) {}
}
```
