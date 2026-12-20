## **Layout & UI**

### 15. What are Modifiers in Compose?

**Answer:**
Modifiers are used to decorate or configure composables. They are:
- **Immutable** - each modification creates a new Modifier
- **Chainable** - order matters
- **Reusable** - can be stored and reused

```kotlin
@Composable
fun ModifierExample() {
    Text(
        text = "Hello",
        modifier = Modifier
            .fillMaxWidth()
            .padding(16.dp)
            .background(Color.Blue)
            .clickable { /* action */ }
    )
}
```

**Common Modifiers:**
- Layout: `size`, `padding`, `fillMaxWidth`, `weight`, `imePadding`, `systemBarsPadding`
- Drawing: `background`, `border`, `clip`, `shadow`, `graphicsLayer`
- Interaction: `clickable`, `draggable`, `scrollable`
- **Order matters:** `Modifier.padding(16.dp).background(Color.Blue)` puts transparent margin *outside* the blue background; `Modifier.background(Color.Blue).padding(16.dp)` paints blue *behind* the padding.

**Flow & Pager Layouts (Compose Foundation):**
- **`FlowRow` / `FlowColumn`:** Automatically wraps chips, tags, or badges onto the next line/column when space runs out.
- **`HorizontalPager` / `VerticalPager`:** Native swipeable pages (`rememberPagerState { pageCount }`), replacing deprecated `accompanist-pager`.

---

### 16. Explain `Row`, `Column`, and `Box` layouts.

**Answer:**

**Row** - Horizontal layout
```kotlin
Row(
    modifier = Modifier.fillMaxWidth(),
    horizontalArrangement = Arrangement.SpaceBetween,
    verticalAlignment = Alignment.CenterVertically
) {
    Text("Left")
    Text("Right")
}
```

**Column** - Vertical layout
```kotlin
Column(
    modifier = Modifier.fillMaxHeight(),
    verticalArrangement = Arrangement.SpaceEvenly,
    horizontalAlignment = Alignment.CenterHorizontally
) {
    Text("Top")
    Text("Bottom")
}
```

**Box** - Stack/Overlay layout
```kotlin
Box(modifier = Modifier.size(200.dp)) {
    Image(...)
    Text(
        "Overlay Text",
        modifier = Modifier.align(Alignment.BottomCenter)
    )
}
```

---

### 17. What are Lazy Composables? How do they work?

**Answer:**
Lazy composables (`LazyColumn`, `LazyRow`, `LazyVerticalGrid`) render only visible items, similar to RecyclerView.

```kotlin
@Composable
fun MessageList(messages: List<Message>) {
    LazyColumn {
        items(
            items = messages,
            key = { it.id } // Important for optimization
        ) { message ->
            MessageItem(message)
        }
    }
}
```

**Benefits:**
- Efficient memory usage
- Smooth scrolling
- Built-in scroll state
- No adapter needed

---

### 18. Why are keys important in Lazy lists?

**Answer:**
Keys help Compose identify items across recompositions, enabling:
- Proper animations
- State preservation
- Performance optimization
- *(Caveat: Every `key` in a `LazyColumn`/`LazyRow` must be **unique** within that list—duplicate keys throw `IllegalArgumentException` at runtime—and `Bundle`-compatible if scroll/item state needs to survive process death.)*

```kotlin
// ❌ Without key - poor performance & state loss on insert/reorder
LazyColumn {
    items(users) { user ->
        UserCard(user)
    }
}

// ✅ With stable key and contentType - preserves state & reuses compositions
LazyColumn {
    items(
        items = users,
        key = { it.id },
        contentType = { it.cardType }
    ) { user ->
        UserCard(user)
    }
}
```

---

### 19. How to create custom layouts in Compose?

**Answer:**
Use the `Layout` composable to create custom layouts with full control over measurement and placement.

```kotlin
@Composable
fun CustomLayout(
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit
) {
    Layout(
        modifier = modifier,
        content = content
    ) { measurables, constraints ->
        // Relax min constraints so each child isn't forced to fill parent minWidth/minHeight
        val childConstraints = constraints.copy(minWidth = 0, minHeight = 0)
        val placeables = measurables.map { it.measure(childConstraints) }

        // Calculate layout size safely (handles empty content & bounded constraints)
        val width = (placeables.maxOfOrNull { it.width } ?: 0).coerceIn(constraints.minWidth, constraints.maxWidth)
        val height = placeables.sumOf { it.height }.coerceIn(constraints.minHeight, constraints.maxHeight)

        // Place children
        layout(width, height) {
            var yPosition = 0
            placeables.forEach { placeable ->
                placeable.placeRelative(0, yPosition)
                yPosition += placeable.height
            }
        }
    }
}
```
