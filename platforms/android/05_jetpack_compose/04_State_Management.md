## **State Management**

### 6. What is State Hoisting?

**Answer:**
State hoisting is a pattern where you move state to a composable's caller to make the composable stateless. This enables:
- Single source of truth
- Reusability
- Easier testing

```kotlin
// Stateful and reusable when the caller does not need to control the query.
@Composable
fun SearchBar() {
    var query by remember { mutableStateOf("") }
    TextField(value = query, onValueChange = { query = it })
}

// Stateless. The caller supplies the current query and handles edits.
@Composable
fun SearchBar(
    query: String,
    onQueryChange: (String) -> Unit
) {
    TextField(value = query, onValueChange = onQueryChange)
}
```

---

### 7. How to create a stateless composable?

**Answer:**
Accept state via parameters and emit events via callbacks instead of holding internal state.

```kotlin
@Composable
fun CheckboxWithLabel(
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit,
    label: String,
    modifier: Modifier = Modifier
) {
    Row(
        modifier = modifier.heightIn(min = 48.dp).toggleable(
            value = checked,
            onValueChange = onCheckedChange,
            role = Role.Checkbox
        ),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Checkbox(checked = checked, onCheckedChange = null)
        Text(text = label)
    }
}
```

---

### 8. What is `derivedStateOf` and when should you use it?

**Answer:**
`derivedStateOf` tracks snapshot reads and exposes a computed `State`. It can avoid invalidating a reader when the computed value stays equal. Other inputs to that reader can still trigger recomposition.

**Use when:**
- Your inputs change **more frequently** than the output you actually care about (e.g., scroll offset changing 60–120 times/sec -> boolean `showScrollToTopButton`, or form fields -> `isSubmitEnabled`).
- **Avoid** using `derivedStateOf` when input and output change at the same rate (e.g., `fullName = "$firstName $lastName"`), as it adds snapshot observer overhead for zero gain.
- If the calculation also reads a non-`State` function parameter (`threshold`), pass it as a key to `remember(threshold) { derivedStateOf { ... } }`.

This excerpt assumes Compose Foundation’s `androidx.compose.foundation.lazy.items` list overload and `kotlinx.coroutines.launch`. Each message needs a unique, stable ID.

```kotlin
data class Message(val id: Long, val body: String)

@Composable
fun MessageList(messages: List<Message>) {
    val listState = rememberLazyListState()
    val coroutineScope = rememberCoroutineScope()

    // Crossing the first-item boundary changes this Boolean.
    val showButton by remember {
        derivedStateOf {
            listState.firstVisibleItemIndex > 0
        }
    }

    Box(modifier = Modifier.fillMaxSize()) {
        LazyColumn(state = listState, modifier = Modifier.fillMaxSize()) {
            items(messages, key = { it.id }) { message ->
                Text(text = message.body)
            }
        }

        if (showButton) {
            FloatingActionButton(
                onClick = { coroutineScope.launch { listState.animateScrollToItem(0) } },
                modifier = Modifier.align(Alignment.BottomEnd)
            ) {
                Text("Top")
            }
        }
    }
}
```

---

### 9. What is `snapshotFlow` and how is it used?

**Answer:**
`snapshotFlow` creates a cold Flow. On collection it evaluates a read-only block and emits its result. Changes to snapshot state read in the block can trigger another evaluation. Only unequal results are emitted, and intermediate states may be skipped. Keep the block free of side effects.

The provider below must read Compose state. Each new normalized query cancels the previous collection action. The suspending search must cooperate with cancellation and own its work until completion. Short queries cancel pending work without submitting a search.

```kotlin
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.snapshotFlow
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.collectLatest

@Composable
fun SearchEffect(
    queryProvider: () -> String,
    onSearch: suspend (String) -> Unit
) {
    val currentQueryProvider by rememberUpdatedState(queryProvider)
    val currentOnSearch by rememberUpdatedState(onSearch)

    LaunchedEffect(Unit) {
        snapshotFlow { currentQueryProvider().trim() }
            .collectLatest { searchQuery ->
                if (searchQuery.length < 3) return@collectLatest
                delay(300)
                currentOnSearch(searchQuery)
            }
    }
}
```

> For a ViewModel alternative see [Real-Time Search with Debouncing](../01_kotlin/03_flows_and_channels/04_real_time_search_debouncing.md). For state-based text input in Compose, use `TextFieldState` with `BasicTextField`.
> See also [05. Side Effects](./05_Side_Effects.md) and [16. Advanced State Management](./16_Advanced_State_Management.md).
