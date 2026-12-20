## **Advanced UI, `Modifier.Node`, M3 Gestures & Adaptive Layouts**

### 53. What is `SubcomposeLayout` and when should you use it?

**Answer:**
`SubcomposeLayout` lets a layout compose children during measurement. Use it when the next slot’s composition depends on incoming constraints or a measured sibling. For ordinary measurement and placement, prefer `Layout`. This example fills bounded axes and wraps unbounded ones. Each slot uses a `Column` to stack its children.

```kotlin
import androidx.compose.foundation.layout.Column
import androidx.compose.runtime.Composable
import androidx.compose.ui.layout.SubcomposeLayout
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Dp

@Composable
fun HeaderDependentLayout(
    header: @Composable () -> Unit,
    content: @Composable (headerHeight: Dp) -> Unit
) {
    SubcomposeLayout { constraints ->
        val looseConstraints = constraints.copy(minWidth = 0, minHeight = 0)
        val headerPlaceable = subcompose("header") {
            Column { header() }
        }.single().measure(looseConstraints)
        val headerHeight = headerPlaceable.height

        val remainingMaxHeight = if (constraints.hasBoundedHeight) {
            (constraints.maxHeight - headerHeight).coerceAtLeast(0)
        } else {
            Constraints.Infinity
        }
        val contentConstraints = looseConstraints.copy(maxHeight = remainingMaxHeight)
        val headerDp = headerHeight.toDp()
        val contentPlaceable = subcompose("content") {
            Column { content(headerDp) }
        }.single().measure(contentConstraints)

        val contentWidth = contentPlaceable.width
        val headerWidth = headerPlaceable.width
        val layoutWidth = if (constraints.hasBoundedWidth) {
            constraints.maxWidth
        } else {
            maxOf(headerWidth, contentWidth).coerceIn(constraints.minWidth, constraints.maxWidth)
        }
        val contentHeight = contentPlaceable.height
        val layoutHeight = if (constraints.hasBoundedHeight) {
            constraints.maxHeight
        } else {
            (headerHeight + contentHeight).coerceIn(constraints.minHeight, constraints.maxHeight)
        }

        layout(layoutWidth, layoutHeight) {
            headerPlaceable.placeRelative(0, 0)
            contentPlaceable.placeRelative(0, headerHeight)
        }
    }
}
```

---

### 54. How to implement a custom Modifier (`Modifier.Node` vs legacy `Modifier.composed`)?

**Answer:**
For reusable custom behavior prefer `Modifier.Node`. A `ModifierNodeElement` creates and updates a node, while an interface such as `DrawModifierNode` defines its behavior. `Modifier.composed` is an older approach that uses composition.

```kotlin
fun Modifier.dashedBorder(
    color: Color,
    strokeWidth: Dp = 1.dp,
    dashLength: Dp = 4.dp,
    gapLength: Dp = 4.dp
): Modifier {
    require(listOf(strokeWidth, dashLength, gapLength).all {
        it.value.isFinite() && it.value > 0f
    })
    return this then DashedBorderElement(color, strokeWidth, dashLength, gapLength)
}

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
        val stroke = strokeWidth.toPx()
        if (stroke >= size.minDimension) return
        val inset = stroke / 2f
        drawRect(
            color = color,
            topLeft = androidx.compose.ui.geometry.Offset(inset, inset),
            size = androidx.compose.ui.geometry.Size(size.width - stroke, size.height - stroke),
            style = Stroke(
                width = stroke,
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
The `onDismiss` overload of Material 3 `SwipeToDismissBox` requires Material 3 1.4.0+. In a lazy list give each row a stable unique key. The example assumes `onDelete` removes the dismissed row by identity and `ItemCard` renders the current item.

```kotlin
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SwipeToDeleteItem(
    item: Item,
    onDelete: (Item) -> Unit
) {
    val currentItem by rememberUpdatedState(item)
    val currentOnDelete by rememberUpdatedState(onDelete)
    // Material 3 1.4.0+ deprecated `confirmValueChange` in favor of `SwipeToDismissBox(..., onDismiss = ...)`
    val dismissState = rememberSwipeToDismissBoxState()

    SwipeToDismissBox(
        state = dismissState,
        enableDismissFromStartToEnd = false,
        onDismiss = { direction ->
            if (direction == SwipeToDismissBoxValue.EndToStart) {
                currentOnDelete(currentItem)
            }
        },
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
2. **In-list reordering.** This example previews the drag and commits one move on release. Use a small list of equal-height rows keyed by stable item IDs. Include spacing in `rowStridePx`. Keep the list order and membership fixed during the gesture. The parent removes the source item and inserts it at the destination index. This excerpt omits auto-scroll.

```kotlin
@Composable
fun ReorderableSimpleRow(
    index: Int,
    itemCount: Int,
    rowStridePx: Float,
    onMove: (from: Int, to: Int) -> Unit,
    content: @Composable () -> Unit
) {
    var dragOffsetY by remember { mutableFloatStateOf(0f) }
    require(index in 0 until itemCount)
    require(rowStridePx.isFinite() && rowStridePx > 0f)
    val currentOnMove by rememberUpdatedState(onMove)

    Box(
        modifier = Modifier
            .offset { IntOffset(0, dragOffsetY.roundToInt()) }
            .pointerInput(index, itemCount, rowStridePx) {
                val minY = -index * rowStridePx
                val maxY = (itemCount - 1 - index) * rowStridePx
                try {
                    detectDragGesturesAfterLongPress(
                        onDragStart = { dragOffsetY = 0f },
                        onDragEnd = {
                            val delta = (dragOffsetY / rowStridePx).roundToInt()
                            val target = (index + delta).coerceIn(0, itemCount - 1)
                            dragOffsetY = 0f
                            if (target != index) currentOnMove(index, target)
                        },
                        onDragCancel = { dragOffsetY = 0f },
                        onDrag = { change, amount ->
                            change.consume()
                            dragOffsetY = (dragOffsetY + amount.y).coerceIn(minY, maxY)
                        }
                    )
                } finally {
                    dragOffsetY = 0f
                }
            }
    ) {
        content()
    }
}
```

3. **Adaptive Layouts for Tablets & Foldables (`material3-adaptive`):**
   - Use `currentWindowAdaptiveInfo().windowSizeClass` for available width and height. On versions supporting large and extra-large width breakpoints, opt in with `supportLargeAndXLargeWidth = true`.
   - The default adaptive navigation suite uses a bar for compact width, compact height or tabletop posture and a rail otherwise. Use `ListDetailPaneScaffold` to adapt list and detail content to the available space.
