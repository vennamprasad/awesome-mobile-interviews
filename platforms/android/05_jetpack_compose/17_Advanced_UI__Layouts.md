## **Advanced UI, `Modifier.Node`, M3 Gestures & Adaptive Layouts**

### 53. What is `SubcomposeLayout` and when should you use it?

**Answer:**
`SubcomposeLayout` defers subcomposition of dependent UI until after an initial measurement pass gives you exact pixel constraints (used internally by `Scaffold`, `LazyColumn`, and `BoxWithConstraints`). **Trade-off:** Subcomposition is more expensive than standard `Layout`—use `Layout` or `IntrinsicSize` unless child composition truly depends on another child's measured size.

```kotlin
@Composable
fun HeaderDependentLayout(
    header: @Composable () -> Unit,
    content: @Composable (headerHeight: Dp) -> Unit
) {
    SubcomposeLayout { constraints ->
        val headerPlaceables = subcompose("header", header).map { it.measure(constraints) }
        val headerHeight = headerPlaceables.maxOfOrNull { it.height } ?: 0

        val contentPlaceables = subcompose("content") {
            content(headerHeight.toDp())
        }.map { it.measure(constraints) }

        layout(constraints.maxWidth, constraints.maxHeight) {
            var y = 0
            headerPlaceables.forEach {
                it.placeRelative(0, y)
                y += it.height
            }
            contentPlaceables.forEach { it.placeRelative(0, y) }
        }
    }
}
```

---

### 54. How to implement a custom Modifier (`Modifier.Node` vs legacy `Modifier.composed`)?

**Answer:**
Modern Compose (`1.5+`) replaces `Modifier.composed` (which forced extra composition overhead on every modifier call site) with **`Modifier.Node`** (`ModifierNodeElement` + `DrawModifierNode` / `LayoutModifierNode`):

```kotlin
fun Modifier.dashedBorder(
    color: Color,
    strokeWidth: Dp = 1.dp,
    dashLength: Dp = 4.dp,
    gapLength: Dp = 4.dp
): Modifier = this then DashedBorderElement(color, strokeWidth, dashLength, gapLength)

private data class DashedBorderElement(
    val color: Color,
    val strokeWidth: Dp,
    val dashLength: Dp,
    val gapLength: Dp
) : ModifierNodeElement<DashedBorderNode>() {
    override fun create() = DashedBorderNode(color, strokeWidth, dashLength, gapLength)

    override fun update(node: DashedBorderNode) {
        node.color = color
        node.strokeWidth = strokeWidth
        node.dashLength = dashLength
        node.gapLength = gapLength
    }

    override fun InspectorInfo.inspectableProperties() {
        name = "dashedBorder"
        properties["color"] = color
        properties["strokeWidth"] = strokeWidth
    }
}

private class DashedBorderNode(
    var color: Color,
    var strokeWidth: Dp,
    var dashLength: Dp,
    var gapLength: Dp
) : Modifier.Node(), DrawModifierNode {
    override fun ContentDrawScope.draw() {
        drawContent()
        drawRect(
            color = color,
            style = Stroke(
                width = strokeWidth.toPx(),
                pathEffect = PathEffect.dashPathEffect(
                    floatArrayOf(dashLength.toPx(), gapLength.toPx())
                )
            )
        )
    }
}
```

*(For shimmer or animated drawing modifiers, use `rememberInfiniteTransition()` with `Modifier.drawWithContent { ... }` rather than legacy `Modifier.composed`.)*

---

### 55. How to implement Swipe-to-Dismiss in Material 3?

**Answer:**
Use Material 3's **`SwipeToDismissBox`** and **`rememberSwipeToDismissBoxState()`** (replacing deprecated Material 2 `SwipeToDismiss`):

```kotlin
@Composable
fun SwipeToDeleteItem(
    item: Item,
    onDelete: (Item) -> Unit
) {
    val currentOnDelete by rememberUpdatedState(onDelete)
    val dismissState = rememberSwipeToDismissBoxState(
        confirmValueChange = { value ->
            if (value == SwipeToDismissBoxValue.EndToStart) {
                currentOnDelete(item)
                true
            } else {
                false
            }
        }
    )

    SwipeToDismissBox(
        state = dismissState,
        enableDismissFromStartToEnd = false,
        backgroundContent = {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(MaterialTheme.colorScheme.errorContainer)
                    .padding(horizontal = 16.dp),
                contentAlignment = Alignment.CenterEnd
            ) {
                Icon(
                    imageVector = Icons.Default.Delete,
                    contentDescription = "Delete",
                    tint = MaterialTheme.colorScheme.onErrorContainer
                )
            }
        }
    ) {
        ItemCard(item)
    }
}
```

---

### 56. How to implement Drag-and-Drop and Adaptive Layouts?

**Answer:**

1. **System / Cross-Widget Drag-and-Drop:** Compose Foundation provides `Modifier.dragAndDropSource` and `Modifier.dragAndDropTarget` for structured drag payloads (`ClipData`).
2. **In-List Reordering:** Track dragged item index and swap when dragged threshold crosses an adjacent item height (remember to invoke `onSwap`!):

```kotlin
@Composable
fun ReorderableSimpleRow(
    index: Int,
    itemCount: Int,
    itemHeightPx: Float,
    onSwap: (from: Int, to: Int) -> Unit,
    content: @Composable () -> Unit
) {
    var dragOffsetY by remember { mutableFloatStateOf(0f) }

    Box(
        modifier = Modifier
            .offset { IntOffset(0, dragOffsetY.roundToInt()) }
            .pointerInput(index, itemCount) {
                detectDragGesturesAfterLongPress(
                    onDragEnd = { dragOffsetY = 0f },
                    onDragCancel = { dragOffsetY = 0f },
                    onDrag = { change, dragAmount ->
                        change.consume()
                        dragOffsetY += dragAmount.y
                        val targetIndex = (index + (dragOffsetY / itemHeightPx).roundToInt())
                            .coerceIn(0, itemCount - 1)
                        if (targetIndex != index) {
                            onSwap(index, targetIndex)
                            dragOffsetY = 0f
                        }
                    }
                )
            }
    ) {
        content()
    }
}
```

3. **Adaptive Layouts for Tablets & Foldables (`material3-adaptive`):**
   - Use **`currentWindowAdaptiveInfo().windowSizeClass`** (`COMPACT`, `MEDIUM`, `EXPANDED`) rather than hardcoding orientation checks.
   - Use **`NavigationSuiteScaffold`** to switch automatically between `NavigationBar` (compact) and `NavigationRail` (medium/expanded), and **`ListDetailPaneScaffold`** for canonical two-pane tablet/foldable layouts.
