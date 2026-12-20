# 🧩 Android Components & Lifecycle Engineering Guide

> **Targeted for Junior – Senior Android Developer Roles**
> **Note:** Covers the 4 core Android components, Activity & Fragment view lifecycles, process death recovery, modern background/FGS restrictions (Android 8–15+), security (`android:exported`, `PendingIntent`), Binder/AIDL IPC, and production scenarios.

![Android](https://img.shields.io/badge/OS-Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Components](https://img.shields.io/badge/Topic-Components-blue?style=for-the-badge)
![Lifecycle](https://img.shields.io/badge/Focus-Lifecycle-orange?style=for-the-badge)

---

## 📖 Table of Contents
- [1. Android Components & `AndroidManifest.xml`](#1-android-components--androidmanifestxml)
- [2. Activity Lifecycle & Configuration vs Process Death](#2-activity-lifecycle--configuration-vs-process-death)
- [3. Fragment & Fragment View Lifecycle](#3-fragment--fragment-view-lifecycle)
- [4. Tasks, Launch Modes & Deep Links / App Links](#4-tasks-launch-modes--deep-links--app-links)
- [5. Services, Background Limits & Foreground Service Types](#5-services-background-limits--foreground-service-types)
- [6. Broadcast Receivers & Runtime Permissions](#6-broadcast-receivers--runtime-permissions)
- [7. Content Providers & `FileProvider`](#7-content-providers--fileprovider)
- [8. Intents, `PendingIntent` & Background Activity Launches](#8-intents-pendingintent--background-activity-launches)
- [9. Binder IPC & AIDL](#9-binder-ipc--aidl)
- [10. Memory Leaks & Real-World Production Scenarios](#10-memory-leaks--real-world-production-scenarios)

---

## 1. Android Components & `AndroidManifest.xml`

Every Android application exposes entry points to the OS through four core components declared in `AndroidManifest.xml` (except dynamically registered Broadcast Receivers):

| Component | Entry Point / Purpose | Has UI? | Runs On |
| :--- | :--- | :---: | :--- |
| **`Activity`** | Single screen / window hosting Views or Jetpack Compose | Yes | Main thread |
| **`Service`** | Background/foreground operations without a UI | No | Main thread (unless offloaded!) |
| **`BroadcastReceiver`** | Responds to system-wide or app-scoped broadcast intents | No | Main thread by default, or the selected registration handler |
| **`ContentProvider`** | Structured cross-app data/file sharing via URI | No | Main thread for `onCreate`. Handle remote data requests concurrently on Binder threads. |

### `android:exported` for apps targeting API 31+
Any component (`<activity>`, `<service>`, `<receiver>`) declaring an `<intent-filter>` **must** explicitly specify `android:exported="true"` or `"false"`, or installation/build fails on `targetSdk >= 31`.
- Set `android:exported="false"` for internal-only components so external apps cannot launch or bind to them.
- Set `android:exported="true"` only for launcher activities, deep-link targets, or intentionally public components (paired with permissions or input validation).

---

## 2. Activity Lifecycle & Configuration vs Process Death

```mermaid
graph TD
    A["onCreate(savedInstanceState)"] --> B["onStart()"]
    B -->|"If savedInstanceState != null"| RI["onRestoreInstanceState(savedInstanceState)"]
    RI --> C["onResume()"]
    B -->|"Fresh start"| C
    C --> D["Resumed"]
    D -->|"Activity leaves resumed state"| E["onPause()"]
    E -->|"Resumes"| C
    E -->|"No longer visible"| F["onStop()"]
    F -->|"Same instance returns"| R["onRestart()"]
    R --> RB["onStart() on restart"]
    RB --> C
    F -->|"Finishing"| G["onDestroy()"]
    F -->|"If saving state, target 28+ on Android 9+"| S["onSaveInstanceState(outState)"]
    S -->|"Configuration recreation"| G
    G -.->|"Replacement instance on config change"| A
    S -->|"Same instance returns"| R
    F -.->|"Process death"| K["Process gone"]
    S -.->|"Process death"| K
    K -.->|"Task restored if available"| A
```

### Lifecycle Callbacks
- **`onCreate(savedInstanceState)`:** Inflate UI (`setContentView` or Compose `setContent`), restore state, wire `ViewModel`.
- **`onStart()`:** Activity becomes visible (may not yet have input focus, e.g., multi-window).
- **`onResume()`** marks the resumed state. Android 10+ supports multiple resumed activities in multi-window mode. Consider `onTopResumedActivityChanged` on API 29+ for exclusive resources.
- **`onPause()`** runs when leaving the resumed state. The activity may remain visible. Losing window focus alone need not cause a pause. Keep this callback brief.
- **`onStop()`:** Activity is no longer visible. Release heavy UI/observer resources (`repeatOnLifecycle(STARTED)` cancels collection here and restarts on `onStart()`).
- **`onRestart()`:** Invoked when returning to a stopped Activity before `onStart()`.
- **`onDestroy()`** runs when the activity is destroyed normally, including for finishing or configuration recreation. Use `isFinishing` and `isChangingConfigurations` to distinguish these cases. Process termination can skip this callback.

### Configuration Changes vs System-Initiated Process Death

| Mechanism | Survives Rotation / Config Change? | Survives OS Process Death? | Storage / Limit |
| :--- | :---: | :---: | :--- |
| **`ViewModel`** | ✅ Yes (`ViewModelStore` retained) | ❌ No | In-memory (large UI state, Flows) |
| **`onSaveInstanceState` / `rememberSaveable`** | Yes, for saved values | If the system restores saved state | Keep the Bundle small because Binder capacity is shared. |
| **`SavedStateHandle` in a ViewModel** | Yes | If the system restores saved state | Store small inputs or IDs. Writes while stopped require another start and stop to be saved. |
| **Room / DataStore** | ✅ Yes | ✅ Yes | Disk persistence (durable user drafts, offline data) |

> When `onSaveInstanceState()` runs on Android 9+ for apps targeting API 28+, it follows `onStop()`. For older targets or older devices it precedes `onStop()`. Finishing can skip saving. Removing the task discards task-scoped saved state.

The following example uses AndroidX Lifecycle 2.5.0+ with saved-state support.

```kotlin
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import kotlinx.coroutines.flow.StateFlow
class CheckoutViewModel(
    private val savedStateHandle: SavedStateHandle
) : ViewModel() {
    val promoCode: StateFlow<String> = savedStateHandle.getStateFlow("promo_code", "")

    fun onPromoChanged(code: String) {
        savedStateHandle["promo_code"] = code
    }
}
```

---

## 3. Fragment & Fragment View Lifecycle

A Fragment has its own lifecycle and can create successive views, each with a shorter lifecycle.

1. The Fragment moves through creation, start and resume, and can stop and restart before destruction. `onAttach` and `onDetach` surround these lifecycle transitions.
2. For a Fragment with a view, set up UI observers in `onViewCreated`. The view lifecycle reaches `DESTROYED` before `onDestroyView`. The diagram shows one possible path when a transaction removes a view.

```mermaid
graph TD
    A["onAttach() -> onCreate()"] --> B["onCreateView() -> onViewCreated() -> onViewStateRestored()"]
    B --> C["onStart() -> onResume() (View Active)"]
    C --> D["onPause() -> onStop() -> onDestroyView()"]
    D -->|"Fragment returns from back stack"| B
    D -->|"Fragment removed permanently"| E["onDestroy() -> onDetach()"]
```

### Critical Fragment Interview Rules
- **Scope UI observation to `viewLifecycleOwner`.** In `onViewCreated` use `viewLifecycleOwner` for LiveData. For Flow, launch in `viewLifecycleOwner.lifecycleScope` and collect inside `viewLifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED)`. A Fragment on the back stack can survive destruction of its view. Attaching fresh observers to that Fragment on every view creation can leave old observers registered.
- **Clear ViewBinding in `onDestroyView()`:** Set `_binding = null` in `onDestroyView()` to avoid retaining the detached view tree in memory.

---

## 4. Tasks, Launch Modes & Deep Links / App Links

### Activity Launch Modes (`android:launchMode` or `Intent` Flags)
- **`standard`** normally creates a new instance in the caller’s task. Intent flags can change task selection.
- **`singleTop` (`FLAG_ACTIVITY_SINGLE_TOP`):** Reuses the existing instance **if it is already at the top** of the task, delivering the new `Intent` to `onNewIntent(intent)` instead of creating a duplicate.
- **`singleTask`** can start a new task or reuse an existing instance in a matching task. Reuse clears activities above it and delivers `onNewIntent()`. With `FLAG_ACTIVITY_CLEAR_TOP` alone a `standard` target can itself be recreated.
- **`singleInstance`:** Activity sits alone in its own dedicated task; any activity it launches opens in a separate task.
- **`singleInstancePerTask` (Android 12+)** runs at the root, once per task. `FLAG_ACTIVITY_MULTIPLE_TASK` or `FLAG_ACTIVITY_NEW_DOCUMENT` can allow instances in separate tasks.

> **Trap:** Inside `onNewIntent(newIntent)`, `Activity.getIntent()` still returns the *original* `Intent` unless you call `setIntent(newIntent)`.

### Deep Links vs Android App Links
- **Custom schemes** such as `myapp://product/42` can be registered by several apps. Android can use a default handler or ask the user to choose.
- **Android App Links** use HTTP(S) filters with `android:autoVerify="true"` and a matching Digital Asset Links statement in `https://example.com/.well-known/assetlinks.json` for the package and SHA-256 signing certificate fingerprint. Verified links normally open directly when enabled. Validate the URI and check authorization before acting on any deep link.

---

## 5. Services, Background Limits & Foreground Service Types

### Service Types & Lifecycle
- **Started services** (via `startService` or `startForegroundService`) remain started until stopped with `stopSelf()` or `stopService()`, or subject to system limits. If the process dies, `START_STICKY` requests recreation and may deliver null when no intent is pending. `START_NOT_STICKY` avoids recreation when no start request is pending. `START_REDELIVER_INTENT` requests redelivery of unfinished work. Make repeated delivery safe.
- **Bound Service (`bindService`):** Client-server interface via `onBind()` returning an `IBinder`; destroyed when all clients unbind (unless also started).
- **Service lifecycle callbacks** normally run on the process main thread. Move blocking I/O and heavy computation to suitable worker dispatchers or executors.

### Android Version Background & Foreground Restrictions

| Android Version | Key Restriction | Required Pattern |
| :--- | :--- | :--- |
| **Android 8.0 (API 26)** | Background service limits apply by default to apps targeting 26+. A grace period and exemptions can apply. | Schedule deferrable work. For permitted foreground starts, promote the service promptly with `startForeground()` within the five-second deadline. |
| **Android 12 (API 31)** | For targets 31+, starting a foreground service from the background normally throws `ForegroundServiceStartNotAllowedException`. | Start from a visible activity or verify a documented exemption, such as a qualifying user-requested exact alarm. |
| **Android 13 (API 33)** | `POST_NOTIFICATIONS` controls non-exempt notifications. Starting an FGS does not require that grant. | Still supply the notification. If denied, non-exempt FGS notices appear in Task Manager and are hidden from the notification drawer. |
| **Android 14 (API 34)** | Targets 34+ must declare appropriate service types and required permissions. Check while-in-use eligibility before creating the service. | Meet each type’s prerequisites, then call `ServiceCompat.startForeground` with the applicable declared type flags. |
| **Android 15 (API 35)** | Targets 35+ have six hours per 24 hours in the background for each of `dataSync` and `mediaProcessing`, shared across services of that type. Bringing the app to the foreground resets the timer. | In `Service.onTimeout(startId, fgsType)` call `stopSelf()` within a few seconds to avoid a crash. |

---

## 6. Broadcast Receivers & Runtime Permissions

### Static vs Dynamic Broadcast Receivers
- **Manifest receivers** in apps targeting 26+ on Android 8+ generally cannot receive implicit broadcasts. Exceptions include exempt broadcasts and broadcasts directed specifically to the app.
- **Context-registered receivers** should use the smallest needed scope. Pair `onStart()` registration with `onStop()` removal, or `onCreate()` with `onDestroy()`.
  - On Android 14+ for targets 34+, framework registrations generally require an export flag, with an exception for system-only broadcasts. With `ContextCompat.registerReceiver` use `RECEIVER_NOT_EXPORTED` for app-only events. Some privileged system senders require `RECEIVER_EXPORTED`. Separate these filters and protect sensitive custom broadcasts with an appropriate sender permission.
- **Legacy Note:** `LocalBroadcastManager` is **deprecated**—use Kotlin `SharedFlow`/`StateFlow` or repository streams for intra-app communication.
- **`goAsync()`** returns a `PendingResult`. Dispatch brief work yourself and call `finish()` in `finally`, including a cleanup path if dispatch fails. The broadcast deadline still applies and varies by broadcast. Use WorkManager for deferrable work.

### Runtime Permissions
On Android 6.0+ request needed dangerous permissions in context using `ActivityResultContracts.RequestPermission` or `RequestMultiplePermissions`. Examples include camera, microphone and, from API 33, `POST_NOTIFICATIONS`. For photos and videos, prefer the system photo picker when possible. For a custom gallery, account for `READ_MEDIA_IMAGES` and `READ_MEDIA_VIDEO` on API 33+ and partial access with `READ_MEDIA_VISUAL_USER_SELECTED` on API 34+.
1. Check `ContextCompat.checkSelfPermission(...)`.
2. If `shouldShowRequestPermissionRationale(...)` is `true`, show an educational UI explaining *why* before launching the system dialog.
3. Request only missing permissions and handle the result. If denied, keep other features available and offer alternatives. A false rationale result alone does not prove permanent denial.

---

## 7. Content Providers & `FileProvider`

- **Purpose:** Encapsulates structured data behind `content://` URIs (`query()`, `insert()`, `update()`, `delete()`, `getType()`).
- **Routing & Observation:** `UriMatcher` maps URI patterns to route codes; `ContentResolver.notifyChange(uri, null)` notifies registered `ContentObserver`s.
- **Securing providers** — Explicitly set `android:exported="false"` for private providers. To share individual files, use a non-exported `FileProvider` with URI grants enabled and narrowly configured paths. Grant temporary read access to the specific `content://` URI with `FLAG_GRANT_READ_URI_PERMISSION`. Exposing `file://` URIs can trigger `FileUriExposedException` for targets 24+ on Android 7+, but detection is not guaranteed.
- **Legacy loaders** — The framework `CursorLoader` and `LoaderManager` APIs were deprecated in API 28. Consider a ViewModel exposing Room flows or Paging data.

---

## 8. Intents, `PendingIntent` & Background Activity Launches

- **Explicit intents** name the target component. **Implicit intents** rely on resolution using fields such as action, data and categories. Handle `ActivityNotFoundException` when launching an external activity. Package visibility can filter query results even when launching is possible.
- **`PendingIntent` Mutability (API 31+ / 34+):**
  - Android 12+ requires apps targeting 31+ to specify mutability. Prefer `FLAG_IMMUTABLE`. When a feature such as inline reply needs `FLAG_MUTABLE`, explicitly name the intended component.
  - For apps targeting 34+ on Android 14+, creating a mutable PendingIntent with neither component nor package generally throws `IllegalArgumentException`. Avoid unsafe opt-outs.
- **Background Activity Launch (BAL) Restrictions:**
  - Android 10+ generally restricts background activity starts. Prefer a notification that lets the user open the activity.
  - On Android 14+ a sender targeting 34+ must opt in to contribute its own start privileges via `ActivityOptions.setPendingIntentBackgroundActivityStartMode`. On Android 15+ a creator targeting 35+ must separately opt in to delegate its privileges via `setPendingIntentCreatorBackgroundActivityStartMode`. Only grant the privileges needed. An applicable launch exception is still required.

---

## 9. Binder IPC & AIDL

Android components across process boundaries communicate over the **Binder kernel driver** (`/dev/binder`):
- **Caller identity** — During an incoming Binder transaction, use `Binder.getCallingUid()` for caller checks alongside permission enforcement. `getCallingPid()` is for diagnostics and can return zero for one-way calls. Never authorize by PID.
- **Shared transaction buffer** — The roughly 1 MB per-process Binder buffer serves concurrent transactions. Even moderate transactions can fail. `TransactionTooLargeException` is a heuristic and can indicate a failed request or reply. Keep saved state and extras small. Pass a URI, file descriptor or ID for large data.
- **`Messenger` vs `AIDL`:**
  - `Messenger`: Simple single-threaded IPC backed by a `Handler` (queues messages sequentially).
  - `AIDL` defines interfaces with argument directions such as `in`, `out` and `inout`. Remote calls can run concurrently on Binder threads. `oneway` makes remote calls asynchronous while local calls remain synchronous on the caller’s thread. Handle remote failures and use `linkToDeath` when a client needs death notifications.

*(See [Android Binder IPC & ART Runtime Internals](../../../engineering/growth-and-internals/04_Android_Binder_IPC_and_ART_Internals.md) for the full kernel-level deep dive.)*

---

## 10. Memory Leaks & Real-World Production Scenarios

### Common Lifecycle Memory Leaks
1. **Retaining an Activity in a singleton** can keep UI objects alive. For app-wide operations, use the application context (`@ApplicationContext` when injecting with Hilt).
2. **Non-static `Handler` / `Runnable` or `Animator` outliving `onDestroy()`:** Remove callbacks/cancel animators in `onStop()`/`onDestroy()`.
3. **Fragment-scoped UI observation** can retain stale views or duplicate subscriptions after view recreation. Use `viewLifecycleOwner` for UI observers.
4. **Uncancelled custom scopes** can outlive their owners. Use `viewModelScope` for ViewModel work and `repeatOnLifecycle` for visible UI collection. Cancel custom scopes when their owners are done.

### Real-World Interview Scenarios
1. **User rotates the screen mid-checkout, then puts the app in the background where the OS kills the process:**
   - *Rotation:* `ViewModel` survives in `ViewModelStore`; UI rebinds immediately.
   - *Process death:* The old ViewModel is lost. When Android restores the task and saved state, the new `CheckoutViewModel` can recover the last saved promo code. To recover a cart, persist its contents separately and reload them using a stable ID. The example above does not persist the cart.
2. **App triggers a location-tracking Foreground Service from a background WorkManager job on Android 14:**
   - For a target 34+ app, background start restrictions and while-in-use checks apply separately. A background worker alone grants neither exemption. Start from a visible activity after confirming location services are enabled and coarse or fine location is granted. Declare the `location` type, `FOREGROUND_SERVICE` and `FOREGROUND_SERVICE_LOCATION`. A disallowed background start can throw `ForegroundServiceStartNotAllowedException` and missing permission eligibility can cause `SecurityException`.
3. **The user denies notifications or taps a notification targeting a `singleTop` activity.**
   - On Android 13+, respect denial and keep the destination accessible inside the app. A non-exempt notification hidden from the drawer cannot provide that entry point.
   - If the activity is already on top, handle the new intent in `onNewIntent`. Call `setIntent` if later code reads `getIntent()`. Handle new instances in `onCreate`. In both paths, validate the destination and authorization before navigating.
