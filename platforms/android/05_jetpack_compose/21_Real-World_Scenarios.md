## **Real-World Scenarios**

### 67. How to implement infinite scrolling/pagination in Compose?

**Answer:**
Use `snapshotFlow` with `distinctUntilChanged()` inside `LaunchedEffect(listState)` (or **Paging 3** `collectAsLazyPagingItems()` for large database-backed feeds), and update state atomically in `ViewModel` via `MutableStateFlow.update`:

```kotlin
@Composable
fun PaginatedList(viewModel: PaginatedViewModel = hiltViewModel()) {
    val items by viewModel.items.collectAsStateWithLifecycle()
    val isLoading by viewModel.isLoading.collectAsStateWithLifecycle()
    val listState = rememberLazyListState()
    val currentIsLoading by rememberUpdatedState(isLoading)

    LaunchedEffect(listState) {
        snapshotFlow {
            val layoutInfo = listState.layoutInfo
            val totalItems = layoutInfo.totalItemsCount
            val lastVisibleIndex = layoutInfo.visibleItemsInfo.lastOrNull()?.index ?: -1
            !currentIsLoading && totalItems > 0 && lastVisibleIndex >= 0 && lastVisibleIndex >= totalItems - 3
        }
            .distinctUntilChanged()
            .filter { it }
            .collect {
                viewModel.loadMore()
            }
    }

    LazyColumn(state = listState) {
        items(items, key = { it.id }) { item ->
            ItemCard(item)
        }

        if (isLoading) {
            item(key = "loading_footer") {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp),
                    contentAlignment = Alignment.Center
                ) {
                    CircularProgressIndicator()
                }
            }
        }
    }
}

class PaginatedViewModel(
    private val repository: ItemRepository
) : ViewModel() {
    private val _items = MutableStateFlow<List<Item>>(emptyList())
    val items = _items.asStateFlow()

    private val _isLoading = MutableStateFlow(false)
    val isLoading = _isLoading.asStateFlow()

    private var currentPage = 0
    private var hasMore = true

    init {
        loadMore()
    }

    fun loadMore() {
        if (_isLoading.value || !hasMore) return

        viewModelScope.launch {
            _isLoading.value = true
            try {
                val newItems = repository.getItems(page = currentPage, pageSize = 20)
                if (newItems.isEmpty()) {
                    hasMore = false
                } else {
                    _items.update { it + newItems }
                    currentPage++
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                // Surface pagination error state (e.g., error banner / retry footer)
            } finally {
                _isLoading.value = false
            }
        }
    }
}
```

---

### 68. How to implement debounced search in Compose?

**Answer:**
Keep the `LaunchedEffect` key constant (`Unit`) when using `snapshotFlow`—never pass `query` as the key to `LaunchedEffect(query)`, or it will cancel and restart the entire `snapshotFlow` pipeline on every keystroke! Better yet, hoist the query into `ViewModel` (`StateFlow`) and use `debounce` + `flatMapLatest` (see [Real-Time Search with Debouncing](../01_kotlin/03_flows_and_channels/04_real_time_search_debouncing.md)).

```kotlin
@OptIn(FlowPreview::class)
@Composable
fun SearchScreen(viewModel: SearchViewModel = hiltViewModel()) {
    var query by rememberSaveable { mutableStateOf("") }
    val searchResults by viewModel.searchResults.collectAsStateWithLifecycle()
    val isSearching by viewModel.isSearching.collectAsStateWithLifecycle()

    LaunchedEffect(Unit) {
        snapshotFlow { query.trim() }
            .distinctUntilChanged()
            .debounce { q -> if (q.length < 3) 0L else 300L }
            .collectLatest { searchQuery ->
                if (searchQuery.length < 3) {
                    viewModel.clearResults()
                } else {
                    viewModel.search(searchQuery)
                }
            }
    }

    Column {
        SearchBarInput(
            query = query,
            onQueryChange = { query = it },
            onClear = { query = "" }
        )

        when {
            isSearching -> LoadingIndicator()
            query.trim().length < 3 -> Text("Type at least 3 characters")
            searchResults.isEmpty() -> Text("No results")
            else -> SearchResults(searchResults)
        }
    }
}
```

---

### 69. How to implement multi-selection in lists (Theme-Aware)?

**Answer:**

```kotlin
@OptIn(ExperimentalMaterial3Api::class, ExperimentalFoundationApi::class)
@Composable
fun MultiSelectList(initialItems: List<Item>) {
    var items by remember { mutableStateOf(initialItems) }
    var selectedIds by rememberSaveable { mutableStateOf(setOf<Int>()) }
    val isSelectionMode = selectedIds.isNotEmpty()

    Scaffold(
        topBar = {
            if (isSelectionMode) {
                TopAppBar(
                    title = { Text("${selectedIds.size} selected") },
                    navigationIcon = {
                        IconButton(onClick = { selectedIds = emptySet() }) {
                            Icon(Icons.Default.Close, contentDescription = "Clear selection")
                        }
                    },
                    actions = {
                        IconButton(onClick = {
                            items = items.filter { it.id !in selectedIds }
                            selectedIds = emptySet()
                        }) {
                            Icon(Icons.Default.Delete, contentDescription = "Delete selected")
                        }
                    }
                )
            }
        }
    ) { padding ->
        LazyColumn(modifier = Modifier.padding(padding)) {
            items(items, key = { it.id }) { item ->
                val isSelected = item.id in selectedIds
                SelectableItem(
                    item = item,
                    isSelected = isSelected,
                    isSelectionMode = isSelectionMode,
                    onShortClick = {
                        if (isSelectionMode) {
                            selectedIds = toggleSelection(item.id, selectedIds)
                        }
                    },
                    onLongClick = {
                        if (!isSelectionMode) {
                            selectedIds = setOf(item.id)
                        }
                    }
                )
            }
        }
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun SelectableItem(
    item: Item,
    isSelected: Boolean,
    isSelectionMode: Boolean,
    onShortClick: () -> Unit,
    onLongClick: () -> Unit
) {
    val backgroundColor = if (isSelected) {
        MaterialTheme.colorScheme.secondaryContainer
    } else {
        MaterialTheme.colorScheme.surface
    }

    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(backgroundColor)
            .combinedClickable(onClick = onShortClick, onLongClick = onLongClick)
            .padding(16.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        if (isSelectionMode) {
            Checkbox(
                checked = isSelected,
                onCheckedChange = { onShortClick() }
            )
        }
        Text(item.title, modifier = Modifier.padding(start = 8.dp))
    }
}

private fun toggleSelection(id: Int, current: Set<Int>): Set<Int> =
    if (id in current) current - id else current + id
```

---

### 70. How to implement the modern Photo Picker & Camera capture in Compose?

**Answer:**
Use Android's privacy-preserving **Photo Picker** (`ActivityResultContracts.PickVisualMedia` / `PickMultipleVisualMedia`) instead of broad `GetContent` or storage permissions, and create temporary camera files off the main thread (`Dispatchers.IO`):

```kotlin
@Composable
fun ImagePickerScreen() {
    var imageUri by rememberSaveable { mutableStateOf<Uri?>(null) }

    val photoPickerLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.PickVisualMedia()
    ) { uri: Uri? ->
        imageUri = uri
    }

    Column(
        modifier = Modifier.fillMaxSize(),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        imageUri?.let { uri ->
            AsyncImage(
                model = uri,
                contentDescription = "Selected photo",
                modifier = Modifier.size(300.dp)
            )
        }

        Button(
            onClick = {
                photoPickerLauncher.launch(
                    PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)
                )
            }
        ) {
            Text("Pick Photo")
        }
    }
}

@Composable
fun MultipleImagePicker(maxItems: Int = 5) {
    // `Uri` is Parcelable (not Serializable), so generic List<Uri> needs a custom Saver or String list in Bundles
    var imageUris by rememberSaveable(
        stateSaver = listSaver(
            save = { list -> list.map { it.toString() } },
            restore = { saved -> saved.map(Uri::parse) }
        )
    ) {
        mutableStateOf<List<Uri>>(emptyList())
    }

    val launcher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.PickMultipleVisualMedia(maxItems = maxItems)
    ) { uris: List<Uri> ->
        imageUris = uris
    }

    Column {
        Button(
            onClick = {
                launcher.launch(
                    PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)
                )
            }
        ) {
            Text("Pick Photos")
        }

        LazyVerticalGrid(
            columns = GridCells.Fixed(3),
            contentPadding = PaddingValues(8.dp)
        ) {
            items(imageUris, key = { it.toString() }) { uri ->
                AsyncImage(
                    model = uri,
                    contentDescription = "Selected grid photo",
                    modifier = Modifier
                        .size(100.dp)
                        .padding(4.dp)
                )
            }
        }
    }
}

@Composable
fun CameraCapture() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var pendingUri by rememberSaveable { mutableStateOf<Uri?>(null) }
    var capturedImageUri by rememberSaveable { mutableStateOf<Uri?>(null) }

    val launcher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.TakePicture()
    ) { success ->
        if (success) {
            capturedImageUri = pendingUri
        }
    }

    Column {
        Button(onClick = {
            scope.launch {
                val uri = withContext(Dispatchers.IO) {
                    val photoFile = File.createTempFile("IMG_", ".jpg", context.cacheDir)
                    FileProvider.getUriForFile(
                        context,
                        "${context.packageName}.provider",
                        photoFile
                    )
                }
                pendingUri = uri
                launcher.launch(uri)
            }
        }) {
            Text("Take Photo")
        }

        capturedImageUri?.let { uri ->
            AsyncImage(
                model = uri,
                contentDescription = "Captured photo",
                modifier = Modifier.size(300.dp)
            )
        }
    }
}
```
