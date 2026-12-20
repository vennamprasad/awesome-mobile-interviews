## **3. Common & Advanced Flow Operators**

### **`flatMapConcat` (Sequential)**
Processes each upstream emission one at a time in order:
```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
fun processUsers(userIds: Flow<String>): Flow<User> =
    userIds.flatMapConcat { id ->
        flow { emit(api.fetchUser(id)) }
    }
```

### **`flatMapMerge` (Concurrent)**
Processes multiple inner flows concurrently up to `concurrency`:
```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
fun processUsersInParallel(userIds: Flow<String>): Flow<User> =
    userIds.flatMapMerge(concurrency = 3) { id ->
        flow { emit(api.fetchUser(id)) }
    }
```

### **`flatMapLatest` & `transformLatest` (Cancel Previous on New Emission)**
When a new item arrives from upstream (such as a `StateFlow<String>` of search queries), the previous inner flow is immediately cancelled:
```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
fun observeSearchResults(queries: Flow<String>): Flow<List<SearchResult>> =
    queries.flatMapLatest { q ->
        flow { emit(api.search(q)) }
    }

@OptIn(ExperimentalCoroutinesApi::class)
fun observeSearchWithLoading(queries: Flow<String>): Flow<List<SearchResult>> =
    queries.transformLatest { q ->
        emit(emptyList()) // Clear previous results immediately while loading
        delay(300)
        emit(api.search(q))
    }
```

### **`transform` (Custom General Operator)**
`transform` lets you emit zero, one, or multiple values for each upstream item (both `map` and `filter` can be expressed via `transform`):
```kotlin
fun <T> Flow<T>.skipNullsAndLog(): Flow<T & Any> = transform { value ->
    if (value != null) {
        Log.d("Flow", "Emitting $value")
        emit(value)
    }
}
```

### **`scan` (Running Accumulation)**
```kotlin
fun cartTotal(items: Flow<Item>): Flow<Double> =
    items
        .map { it.price }
        .scan(0.0) { total, price -> total + price }
```

### **`buffer` & `conflate` (Backpressure)**
- **`buffer(capacity)`**: Runs producer and consumer in separate coroutines so slow downstream processing doesn't block upstream emissions up to `capacity`.
- **`conflate()`**: Drops intermediate values when the collector is slower than the producer, delivering only the latest value.

```kotlin
fun processLargeDataset(): Flow<ProcessedData> = flow {
    repeat(100) { emit(fetchData(it)) }
}
    .buffer(capacity = 10)
    .map { processData(it) }
```
