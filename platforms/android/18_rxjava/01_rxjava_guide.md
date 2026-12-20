# 💊 RxJava Interview Guide (Legacy Reference)
> **Legacy Reference — Targeted for Senior Android Developer / Team Lead Roles**
> **Note:** Kotlin Coroutines & Flow are preferred for modern Android apps, while many mature production codebases still maintain **RxJava 2 / RxJava 3**. *(See [RxJava Hub](./README.md) for RxJava-to-Flow mappings.)*

![RxJava](https://img.shields.io/badge/RxJava-B7178C?style=for-the-badge&logo=reactivex&logoColor=white)
![Reactive](https://img.shields.io/badge/Pattern-Reactive-blue?style=for-the-badge)
![Android](https://img.shields.io/badge/Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)

---

## 📖 Table of Contents
- [1. Fundamental Reactive Types](#1-fundamental-types)
- [2. Backpressure & `Flowable`](#2-backpressure)
- [3. Operators (`map` vs `flatMap` vs `concatMap` vs `switchMap`)](#3-map-vs-flatmap-vs-concatmap-vs-switchmap)
- [4. Schedulers (`subscribeOn` vs `observeOn`)](#4-schedulers-subscribeon-vs-observeon)
- [5. Subjects & Cold vs Hot Observables](#5-types-of-subjects)
- [6. Error Handling & Memory Leak Prevention (`CompositeDisposable`)](#6-error-handling--rxjavaplugins)

---

## ✅ Overview

**RxJava** implements the Reactive Extensions pattern for composing asynchronous event streams.
- **RxJava 2 vs RxJava 3:** RxJava 2 uses `io.reactivex.*`, whereas RxJava 3 moved to `io.reactivex.rxjava3.*` and tightened `null` rejection and `Disposable` / `Maybe` semantics.
- **RxAndroid:** Provides `AndroidSchedulers.mainThread()` for UI thread dispatch.

---

## 🧩 Interview Questions (Q&A)

### 1. Fundamental Types
*   **`Observable`**: Emits `0..n` items, then completes or errors. **No backpressure.**
*   **`Flowable`**: Like `Observable`, but supports **Backpressure** (`Subscription.request(n)`).
*   **`Single`**: Emits **exactly one** item (`onSuccess`) or an error (`onError`). Ideal for one-shot REST calls.
*   **`Maybe`**: Emits `0` or `1` item, or an error (e.g., optional cache/DB lookup).
*   **`Completable`**: Emits no items—only completion (`onComplete`) or error (e.g., DB write/delete).

### 2. Backpressure
**Backpressure** occurs when an upstream `Flowable` emits items faster than downstream can consume them. Common `BackpressureStrategy` modes:
*   `BUFFER`: Buffers items in memory (risks `OutOfMemoryError` if unbounded).
*   `DROP`: Drops items that arrive while downstream isn't requesting.
*   `LATEST`: Keeps only the latest item, overwriting older unconsumed items.

### 3. `map` vs `flatMap` vs `concatMap` vs `switchMap`
*   **`map`**: Synchronous 1-to-1 transformation (`T -> R`).
*   **`flatMap`**: Maps `T -> ObservableSource<R>` and merges emissions **concurrently** (interleaved; order is **not** guaranteed).
*   **`concatMap`**: Like `flatMap`, but subscribes to inner streams **sequentially** (order **is** preserved).
*   **`switchMap`**: Disposes the previous inner stream whenever a new upstream item arrives (ideal for live search).

### 4. Schedulers (`subscribeOn` vs `observeOn`)
*   **`subscribeOn(Scheduler)`:** Sets the scheduler where the **upstream source subscription and emission work** runs. You *can* call `subscribeOn()` multiple times in a chain, but **the call closest to the upstream source wins** (subsequent `subscribeOn()` calls only affect upstream operators up to the earlier `subscribeOn`).
*   **`observeOn(Scheduler)`:** Switches the scheduler for all **downstream** operators and subscribers. Calling `observeOn()` multiple times changes threads at each boundary.

```kotlin
api.getUser()
    .subscribeOn(Schedulers.io()) // Network call runs on IO
    .map { user -> user.copy(name = "Prefix " + user.name) } // Still on IO
    .observeOn(AndroidSchedulers.mainThread()) // Switch downstream to Main
    .subscribe(
        { user -> showOnUi(user) },
        { error -> showError(error) } // Always provide onError!
    )
```

### 5. Types of Subjects
Subjects act as both `Observer` and `Observable` (hot streams; note **RxRelay** avoids terminating on `onComplete`/`onError`):
*   **`PublishSubject`**: Emits only subsequent items to new subscribers.
*   **`BehaviorSubject`**: Emits the most recent item (or default) followed by subsequent items.
*   **`ReplaySubject`**: Replays all (or `N` buffered) past items to new subscribers.
*   **`AsyncSubject`**: Emits only the **last** item once `onComplete()` is called.

#### Cold vs Hot Observables
*   **Cold:** Starts executing lazily per subscriber (e.g., Retrofit `Single`, Room `Flowable`).
*   **Hot:** Emits independently of subscribers; subscribers share the stream (e.g., `Subject`, UI click streams).

### 6. Error Handling & `RxJavaPlugins`
*   **`onErrorReturn` / `onErrorReturnItem`:** Replaces an error with a fallback item.
*   **`onErrorResumeNext`:** Switches to a fallback `Observable`/`Single` stream on error.
*   **`retryWhen`:** Retries upstream on transient errors with delay/backoff.
*   **Always handle `onError`:** Calling `.subscribe { ... }` without an `onError` consumer throws `OnErrorNotImplementedException` (crashing the app) if the stream errors—even if disposed concurrently after cancellation, unless a global `RxJavaPlugins.setErrorHandler { ... }` handles `UndeliverableException`!

### 7. Avoiding Memory Leaks (`CompositeDisposable`)
Always clear disposables in the **symmetric lifecycle callback** (if you subscribe in `onStart()`, clear in `onStop()`; if you subscribe in `onCreate()`, dispose/clear in `onDestroy()`). Calling `add()` in `onStart()` and `clear()` only in `onDestroy()` leaks duplicate subscriptions every time the user backgrounds and foregrounds the app!

```kotlin
private val disposables = CompositeDisposable()

override fun onStart() {
    super.onStart()
    disposables.add(
        userStream
            .observeOn(AndroidSchedulers.mainThread())
            .subscribe(
                { renderUser(it) },
                { logError(it) }
            )
    )
}

override fun onStop() {
    disposables.clear() // Symmetric cleanup; keeps CompositeDisposable reusable
    super.onStop()
}
```
