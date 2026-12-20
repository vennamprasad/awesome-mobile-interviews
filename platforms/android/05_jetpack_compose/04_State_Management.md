## **State Management**

### 6. What is State Hoisting?

**Answer:**
State hoisting is a pattern where you move state to a composable's caller to make the composable stateless. This enables:
- Single source of truth
- Reusability
- Easier testing

```kotlin
// ❌ Stateful (not reusable)
@Composable
fun SearchBar() {
    var query by remember { mutableStateOf("") }
    TextField(value = query, onValueChange = { query = it })
}

// ✅ Stateless (reusable)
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
        modifier = modifier.toggleable(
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
`derivedStateOf` converts one or more Compose `State` objects into another `State` and **only triggers recomposition when the derived result changes**, even if the underlying inputs change on every frame.

**Use when:**
- Your inputs change **more frequently** than the output you actually care about (e.g., scroll offset changing 60–120 times/sec -> boolean `showScrollToTopButton`, or form fields -> `isSubmitEnabled`).
- **Avoid** using `derivedStateOf` when input and output change at the same rate (e.g., `fullName = "$firstName $lastName"`), as it adds snapshot observer overhead for zero gain.
- If the calculation also reads a non-`State` function parameter (`threshold`), pass it as a key to `remember(threshold) { derivedStateOf { ... } }`.

```kotlin
@Composable
fun MessageList(messages: List<Message>) {
    val listState = rememberLazyListState()
    val coroutineScope = rememberCoroutineScope()

    // Only recomposes when result changes (not on every scroll)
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
                Icon(Icons.Default.ArrowUpward, "Scroll to top")
            }
        }
    }
}
```

---

### 9. What is `snapshotFlow` and how is it used?

**Answer:**
`snapshotFlow` bridges Compose's Snapshot state system into a cold Kotlin `Flow`, emitting whenever any `State` read inside its block changes (and automatically deduplicating structurally equal emissions like `distinctUntilChanged`).

```kotlin
@OptIn(FlowPreview::class)
@Composable
fun SearchEffect(
    queryProvider: () -> String,
    onSearch: suspend (String) -> Unit
) {
    val currentQueryProvider by rememberUpdatedState(queryProvider)
    val currentOnSearch by rememberUpdatedState(onSearch)

    LaunchedEffect(Unit) {
        snapshotFlow { currentQueryProvider() }
            .map { it.trim() }
            .debounce(300)
            .collectLatest { searchQuery ->
                if (searchQuery.length >= 3) {
                    currentOnSearch(searchQuery)
                }
            }
    }
}
```

> **Note:** For production text search in ViewModels, prefer `MutableStateFlow` + `flatMapLatest` (see [Real-Time Search with Debouncing](../01_kotlin/03_flows_and_channels/04_real_time_search_debouncing.md)) and `BasicTextField` `TextFieldState` for Compose text input state.
> See also [05. Side Effects](./05_Side_Effects.md) and [16. Advanced State Management](./16_Advanced_State_Management.md).
