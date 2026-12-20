## **Layout & UI**

### 15. What are Modifiers in Compose?

**Answer:**
Modifiers are used to decorate or configure composables. They are:
- **Immutable** — chaining leaves the existing modifier unchanged.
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
- Layout modifiers include `size`, `padding`, `fillMaxWidth`, `imePadding` and `systemBarsPadding`. Use `weight` on direct children in `RowScope` or `ColumnScope`.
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
    Box(Modifier.matchParentSize().background(Color.LightGray))
    Text(
        "Overlay Text",
        modifier = Modifier.align(Alignment.BottomCenter)
    )
}
```

---

### 17. What are Lazy Composables? How do they work?

**Answer:**
Lazy composables such as `LazyColumn` and `LazyRow` compose and lay out content on demand and can prefetch items outside the viewport.

```kotlin
@Composable
fun LazyMessageList(messages: List<Message>) {
    LazyColumn {
        items(
            items = messages,
            key = { it.id } // Important for optimization
        ) { message ->
            Text(message.body)
        }
    }
}
```

**Benefits:**
- Efficient memory usage
- Work can scale with the viewport instead of the entire dataset
- Built-in scroll state
- No adapter needed

---

### 18. Why are keys important in Lazy lists?

**Answer:**
Keys help Compose identify items across recompositions, enabling:
- Proper animations
- State preservation
- Performance optimization
- Use stable, unique keys within each lazy list. On Android choose Bundle-compatible keys such as a Long ID to support item state restoration.

```kotlin
// Position-based identity can move remembered state to the wrong user after reorder.
LazyColumn {
    items(users) { user ->
        UserCard(user)
    }
}

// Stable IDs track users. contentType groups compatible item compositions.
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
This `Layout` stacks a small number of children vertically. Give each child at most the remaining height so placement stays inside a bounded parent. Later children can receive zero height. Use a scrolling list if every item must remain accessible.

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
        var heightUsed = 0
        val placeables = measurables.map { child ->
            val maxHeight = if (constraints.hasBoundedHeight) {
                constraints.maxHeight - heightUsed
            } else {
                constraints.maxHeight
            }
            val measured = child.measure(
                constraints.copy(minWidth = 0, minHeight = 0, maxHeight = maxHeight)
            )
            heightUsed += measured.height
            measured
        }
        val width = maxOf(constraints.minWidth, placeables.maxOfOrNull { it.width } ?: 0)
        val height = maxOf(constraints.minHeight, heightUsed)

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
