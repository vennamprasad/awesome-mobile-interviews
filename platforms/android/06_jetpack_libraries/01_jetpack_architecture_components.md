# 🚀 Jetpack Architecture Components
> **Targeted for Mid – Senior Android Developer / Team Lead Roles**
> **Note:** Official AndroidX libraries that standardize lifecycle management, state preservation, background work, navigation, and pagination.

![Jetpack](https://img.shields.io/badge/Android-Jetpack-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Architecture](https://img.shields.io/badge/Architecture-Clean-blue?style=for-the-badge)
![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)

---

## 📖 Table of Contents
- [1. `ViewModel` Internals & `SavedStateHandle`](#1-viewmodel-internals--savedstatehandle)
- [2. `LiveData` vs `StateFlow` & Lifecycle Observers](#2-livedata-vs-stateflow--lifecycle-observers)
- [3. `WorkManager` (`CoroutineWorker`, Constraints & Expedited Work)](#3-workmanager-coroutineworker-constraints--expedited-work)
- [4. Navigation Component (Type-Safe Compose & XML)](#4-navigation-component-type-safe-compose--xml)
- [5. Paging 3 & Room Integration](#5-paging-3--room-integration)

---

## ✅ Overview

**Android Jetpack** unbundles core architecture, UI, and behavior libraries from OS releases so apps adopt modern APIs consistently across Android versions. *(Note: legacy components such as `Slices` have been deprecated/removed.)*

---

## 1. `ViewModel` Internals & `SavedStateHandle`

### How `ViewModel` Survives Configuration Changes
- `ViewModelProvider` stores instances inside a **`ViewModelStore`** owned by a `ViewModelStoreOwner` (`ComponentActivity`, `Fragment`, or `NavBackStackEntry`).
- During configuration changes (like rotation), `ComponentActivity` retains its `ViewModelStore` across destruction via `NonConfigurationInstances`, returning the exact same `ViewModel` instance on recreation.
- When the owner permanently discards its ViewModelStore, clearing each ViewModel cancels its default `viewModelScope` before calling `onCleared()`.
- **`CreationExtras`:** Modern `ViewModelProvider.Factory` receives `CreationExtras` (`APPLICATION_KEY`, `SAVED_STATE_REGISTRY_OWNER_KEY`, etc.) for clean factory creation.

### `ViewModel` vs `SavedStateHandle` (`onSaveInstanceState`)
- **`ViewModel`:** Survives **configuration changes** in memory; **destroyed** on OS-initiated process death.
- **`SavedStateHandle`:** Bridges `SavedStateRegistry` into `ViewModel` so small key parameters (IDs, filters, search query) survive **both** configuration changes and **process death** (`savedStateHandle.getStateFlow("query", "")`). Remember it shares the 1 MB Binder transaction limit—store large datasets in Room/DataStore.

---

## 2. `LiveData` vs `StateFlow` & Lifecycle Observers

### `LiveData` vs `StateFlow`
| Feature | `LiveData` (Legacy / Java-friendly) | `StateFlow` (Modern Kotlin) |
| :--- | :--- | :--- |
| **Lifecycle Awareness** | Built-in (`STARTED`/`RESUMED`) | Collect via `repeatOnLifecycle(STARTED)` or `collectAsStateWithLifecycle()` |
| **Thread / Nullability** | Main-thread `setValue`; `getValue()` is nullable (`@Nullable`) | Thread-safe; always has a non-null or explicitly typed initial value |
| **Operators & KMP** | `LiveData.map` / `switchMap` extensions *(formerly `Transformations` pre-2.6)*; Android-bound | Full Kotlin Flow operators; pure Kotlin (works in Domain / KMP) |

### Modern Lifecycle Observers (`DefaultLifecycleObserver` vs Deprecated `@OnLifecycleEvent`)
> **Deprecation Notice:** `@OnLifecycleEvent` was **deprecated in Lifecycle 2.4.0** (it required `kapt` annotation processing or reflection). Implement **`DefaultLifecycleObserver`** or **`LifecycleEventObserver`** instead:

```kotlin
class LocationLifecycleObserver(
    private val tracker: LocationTracker
) : DefaultLifecycleObserver {
    override fun onStart(owner: LifecycleOwner) {
        tracker.start()
    }

    override fun onStop(owner: LifecycleOwner) {
        tracker.stop()
    }
}
```

---

## 3. `WorkManager` (`CoroutineWorker`, Constraints & Expedited Work)

`WorkManager` schedules **deferrable, persisted** background work backed by an internal SQLite database so it survives app exits and device reboots while respecting system constraints (`JobScheduler` on API 23+; note user **force-stop** cancels scheduled work until the app is launched again).

- **Use `WorkManager` for:** Offline-first outbox uploads, log/analytics syncing, periodic sync (`PeriodicWorkRequest`, **minimum 15-minute interval**), or expedited/long-running worker tasks (`setExpedited()` / `setForeground()`, which on Android 14+ requires declaring `foregroundServiceType` in the manifest and `ForegroundInfo`—and note Android 15+ caps `dataSync` foreground services at 6 hours per 24h; for long user-triggered downloads/uploads on API 34+, prefer User-Initiated Data Transfer jobs via `JobInfo.Builder.setUserInitiated(true)`).
- **Do NOT use `WorkManager` for:** In-app immediate UI operations (use `viewModelScope` Coroutines) or exact wall-clock alarms (use `AlarmManager`).

```kotlin
class SyncWorker(
    appContext: Context,
    params: WorkerParameters
) : CoroutineWorker(appContext, params) {

    override suspend fun doWork(): Result = try {
        syncRepository.pushPendingEvents()
        Result.success()
    } catch (e: CancellationException) {
        throw e
    } catch (e: IOException) {
        Result.retry()
    }
}

val request = OneTimeWorkRequestBuilder<SyncWorker>()
    .setConstraints(
        Constraints.Builder()
            .setRequiredNetworkType(NetworkType.CONNECTED)
            .build()
    )
    .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
    .build()

WorkManager.getInstance(context).enqueueUniqueWork(
    "sync_outbox",
    ExistingWorkPolicy.APPEND_OR_REPLACE, // Or KEEP when redundant work should be ignored rather than chained after in-flight work
    request
)
```
- Supports **task chaining**: `workManager.beginWith(stepA).then(stepB).enqueue()`.
- **`setExpedited(OutOfQuotaPolicy.RUN_AS_NON_EXPEDITED_WORK_REQUEST)`:** Requests immediate background execution for important short tasks (subject to Android 12+ app standby bucket quotas).

---

## 4. Navigation Component (Type-Safe Compose & XML)

- **Modern Compose (Navigation 2.8+):** Define destinations as `@Serializable` objects/data classes and extract arguments safely via `backStackEntry.toRoute<Route>()` or `savedStateHandle.toRoute<Route>()`. (See [07. Compose Navigation](../05_jetpack_compose/07_Navigation.md).)
- **XML Navigation (Legacy Views):** Centralizes `FragmentTransaction`s, back stack management, deep links, and **Safe Args** Gradle plugin for type-safe `Bundle` generation.

---

## 5. Paging 3 & Room Integration

**Paging 3** loads large datasets incrementally into memory with built-in loading/error states:
- **`PagingSource<Key, Value>`:** Loads pages from a single source (Room DB or network API).
- **`RemoteMediator<Key, Value>` *(`@ExperimentalPagingApi`)*:** Coordinates network page fetching into a local **Room** database acting as the Single Source of Truth.
- **`Pager` + `cachedIn(viewModelScope)`:** Exposes `Flow<PagingData<T>>` to `LazyPagingItems` (Compose) or `PagingDataAdapter` (RecyclerView), surfacing `LoadState` (`Loading`, `NotLoading`, `Error`) per append/prepend/refresh boundary.
