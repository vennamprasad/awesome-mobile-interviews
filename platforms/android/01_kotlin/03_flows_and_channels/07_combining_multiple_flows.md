## **7. Combining Multiple Flows**

### **Problem**: Merge state or emissions from multiple independent data streams

### **1. `combine` (Recomputes whenever ANY upstream emits after all have emitted once)**
Once every input flow has produced at least one value, `combine` triggers the transform on **every** subsequent emission from any flow using the latest values of the others.

```kotlin
class DashboardViewModel(repository: DashboardRepository) : ViewModel() {
    private val userFlow = repository.observeUser()
    private val notificationsFlow = repository.observeNotifications()
    private val settingsFlow = repository.observeSettings()

    val dashboardState: StateFlow<DashboardState> = combine(
        userFlow,
        notificationsFlow,
        settingsFlow
    ) { user, notifications, settings ->
        DashboardState.Ready(
            user = user,
            unreadCount = notifications.count { !it.isRead },
            isDarkMode = settings.isDarkMode
        )
    }.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = DashboardState.Loading
    )
}
```

### **2. `zip` (Pairs 1-to-1 emissions in lockstep)**
Waits until both flows emit a fresh pair and completes as soon as the shorter flow finishes:

```kotlin
val flow1 = flowOf(1, 2, 3)
val flow2 = flowOf("A", "B", "C")

flow1.zip(flow2) { num, letter ->
    "$num$letter"
}.collect { println(it) } // 1A, 2B, 3C
```

### **3. `merge` (Interleaves emissions as they arrive)**
Combines multiple flows of the **same type** concurrently without preserving cross-flow ordering.
> **Pitfall:** Avoid `merge(localFlow, remoteFlow)` if `remoteFlow` can finish earlier and then be overwritten by a delayed `localFlow` snapshot. In offline-first apps, write remote results into the local database and observe the database as the single source of truth.
