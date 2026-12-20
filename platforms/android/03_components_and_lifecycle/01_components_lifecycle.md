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
| **`BroadcastReceiver`** | Responds to system-wide or app-scoped broadcast intents | No | Main thread (briefly) |
| **`ContentProvider`** | Structured cross-app data/file sharing via URI | No | Binder pool (or Main for `onCreate`) |

### `android:exported` (Mandatory Since Android 12 / API 31)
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
    C --> D["Activity Running (Foreground Focus)"]
    D -->|"Dialog / Multi-window loses focus"| E["onPause()"]
    E -->|"Regains focus"| C
    E -->|"No longer visible"| F["onStop()"]
    F -->|"User navigates back"| R["onRestart()"]
    R --> B
    F -->|"Config Change or Pre-Kill (API 28+: after onStop)"| S["onSaveInstanceState(outState)"]
    S -->|"Config Change / Finishing"| G["onDestroy()"]
    F -->|"Finishing (isFinishing == true)"| G
    S -.->|"OS kills background process (Process Death)"| K["Process Killed"]
    K -.->|"User returns to task -> Recreates with Bundle"| A
```

### Lifecycle Callbacks
- **`onCreate(savedInstanceState)`:** Inflate UI (`setContentView` or Compose `setContent`), restore state, wire `ViewModel`.
- **`onStart()`:** Activity becomes visible (may not yet have input focus, e.g., multi-window).
- **`onResume()`:** Activity is in the foreground and interactive. Start camera/animations/sensors here; pause them in `onPause()`.
- **`onPause()`:** Activity loses focus (e.g., translucent dialog or split-screen focus shift). Keep work minimal so transitions don't lag.
- **`onStop()`:** Activity is no longer visible. Release heavy UI/observer resources (`repeatOnLifecycle(STARTED)` cancels collection here and restarts on `onStart()`).
- **`onRestart()`:** Invoked when returning to a stopped Activity before `onStart()`.
- **`onDestroy()`:** Final cleanup before destruction. Check `isFinishing` vs `isChangingConfigurations` to distinguish permanent exit from rotation.

### Configuration Changes vs System-Initiated Process Death

| Mechanism | Survives Rotation / Config Change? | Survives OS Process Death? | Storage / Limit |
| :--- | :---: | :---: | :--- |
| **`ViewModel`** | ✅ Yes (`ViewModelStore` retained) | ❌ No | In-memory (large UI state, Flows) |
| **`onSaveInstanceState` / `rememberSaveable`** | ✅ Yes | ✅ Yes | Parcelable `Bundle` over Binder (**shares 1 MB process Binder limit** — avoid large lists/Bitmaps!) |
| **`SavedStateHandle` (in `ViewModel`)** | ✅ Yes | ✅ Yes | Bridges `SavedStateRegistry` directly into `ViewModel` (`getStateFlow()`) |
| **Room / DataStore** | ✅ Yes | ✅ Yes | Disk persistence (durable user drafts, offline data) |

> **Version note:** Starting in Android 9 (API 28), `onSaveInstanceState()` is always called **after** `onStop()`. On API < 28, it ran before `onStop()` (and could run before or after `onPause()`).

```kotlin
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

Fragments have **two distinct lifecycles**:
1. **Fragment instance lifecycle** (`onAttach` $\rightarrow$ `onCreate` $\rightarrow$ `onDestroy` $\rightarrow$ `onDetach`).
2. **Fragment View lifecycle** (`onCreateView` $\rightarrow$ `onViewCreated` $\rightarrow$ `onViewStateRestored` $\rightarrow$ `onStart` $\rightarrow$ `onResume` $\rightarrow$ `onPause` $\rightarrow$ `onStop` $\rightarrow$ `onDestroyView`).

```mermaid
graph TD
    A["onAttach() -> onCreate()"] --> B["onCreateView() -> onViewCreated() -> onViewStateRestored()"]
    B --> C["onStart() -> onResume() (View Active)"]
    C --> D["onPause() -> onStop() -> onDestroyView()"]
    D -->|"Fragment returns from back stack"| B
    D -->|"Fragment removed permanently"| E["onDestroy() -> onDetach()"]
```

### Critical Fragment Interview Rules
- **Always use `viewLifecycleOwner`** (not `this`) when collecting Flows (`viewLifecycleOwner.lifecycleScope.launch { viewLifecycleOwner.repeatOnLifecycle(STARTED) { ... } }`) or observing `LiveData` inside `onViewCreated()`. When a Fragment enters the back stack, its View is destroyed (`onDestroyView`) while the Fragment instance stays alive (`onDestroy` is *not* called); observing with `this` leaks duplicate observers every time the Fragment returns!
- **Clear ViewBinding in `onDestroyView()`:** Set `_binding = null` in `onDestroyView()` to avoid retaining the detached view tree in memory.

---

## 4. Tasks, Launch Modes & Deep Links / App Links

### Activity Launch Modes (`android:launchMode` or `Intent` Flags)
- **`standard` (default):** Creates a new instance on top of the caller's task every time.
- **`singleTop` (`FLAG_ACTIVITY_SINGLE_TOP`):** Reuses the existing instance **if it is already at the top** of the task, delivering the new `Intent` to `onNewIntent(intent)` instead of creating a duplicate.
- **`singleTask` (no direct Intent-flag equivalent; closest stack-clearing pattern is `FLAG_ACTIVITY_NEW_TASK | FLAG_ACTIVITY_CLEAR_TOP | FLAG_ACTIVITY_SINGLE_TOP`):** Ensures at most one instance exists for its `taskAffinity` (routing to a dedicated root task if launched from a different affinity); if it already exists in the target task, activities above it are popped and `onNewIntent()` is called (note: `FLAG_ACTIVITY_CLEAR_TOP` *without* `FLAG_ACTIVITY_SINGLE_TOP` destroys and recreates `standard` activities instead).
- **`singleInstance`:** Activity sits alone in its own dedicated task; any activity it launches opens in a separate task.
- **`singleInstancePerTask` (Android 12+):** Always runs as the root of its task, allowing multiple instances in separate tasks if `FLAG_ACTIVITY_MULTIPLE_TASK` is set.

> **Trap:** Inside `onNewIntent(newIntent)`, `Activity.getIntent()` still returns the *original* `Intent` unless you call `setIntent(newIntent)`.

### Deep Links vs Android App Links
- **Custom Scheme Deep Links (`myapp://product/42`):** Any app can register the same scheme, triggering an OS disambiguation chooser if multiple apps match.
- **Android App Links (`https://example.com/product/42` + `android:autoVerify="true"`):** Verified by the OS against `https://example.com/.well-known/assetlinks.json` (matching your app's signing certificate SHA-256). Verified App Links open directly in your app without a chooser.

---

## 5. Services, Background Limits & Foreground Service Types

### Service Types & Lifecycle
- **Started Service (`startService` / `startForegroundService`):** Runs until `stopSelf()` or `stopService()`. Return `START_STICKY` (restart with null intent), `START_NOT_STICKY` (don't restart), or `START_REDELIVER_INTENT` (restart with last intent) from `onStartCommand()`.
- **Bound Service (`bindService`):** Client-server interface via `onBind()` returning an `IBinder`; destroyed when all clients unbind (unless also started).
- **Important:** Services run on the **main thread** by default—offload I/O and CPU work to Coroutines/threads.

### Android Version Background & Foreground Restrictions

| Android Version | Key Restriction | Required Pattern |
| :--- | :--- | :--- |
| **Android 8.0 (API 26)** | Background apps cannot run background services freely; `startService()` throws `IllegalStateException` in background | Use `WorkManager` for deferrable work; use `startForegroundService()` + call `startForeground()` within ~5s |
| **Android 12 (API 31)** | Apps in the background generally **cannot start Foreground Services** (`ForegroundServiceStartNotAllowedException`) except specific exemptions (e.g., high-priority FCM, alarm, boot) | Start FGS while app is in foreground or use `WorkManager` expedited work |
| **Android 13 (API 33)** | Notification requires runtime `POST_NOTIFICATIONS` permission | Request `POST_NOTIFICATIONS` so FGS notification is visible (FGS still runs if denied, with its notification hidden from the notification drawer while remaining visible in the FGS Task Manager) |
| **Android 14 (API 34)** | Mandatory `android:foregroundServiceType` (e.g., `location`, `mediaPlayback`, `dataSync`, `camera`) + matching `FOREGROUND_SERVICE_*` manifest permission + active runtime permissions before `startForeground()` | Declare `ServiceCompat.startForeground(..., type)` and verify runtime prerequisites |
| **Android 15 (API 35)** | `dataSync` and `mediaProcessing` FGS types capped at **6 hours per 24h** | Override `Service.onTimeout(startId, fgsType)` and immediately call `stopSelf()` to avoid `ForegroundServiceDidNotStopInTimeException` |

---

## 6. Broadcast Receivers & Runtime Permissions

### Static vs Dynamic Broadcast Receivers
- **Static (Manifest-declared):** Android 8.0 (API 26) banned most implicit broadcasts from waking manifest-declared receivers (battery optimization). Only exempted system broadcasts (e.g., `BOOT_COMPLETED`, `LOCALE_CHANGED`) or explicit intents work statically.
- **Dynamic (`ContextCompat.registerReceiver`):** Tied to the registering `Context` lifecycle (register in `onStart()`, unregister in `onStop()` or `onDestroy()`).
  - **Android 13 (API 33) / Android 14 (API 34+):** Always call `ContextCompat.registerReceiver(context, receiver, filter, ContextCompat.RECEIVER_NOT_EXPORTED)` (or `RECEIVER_EXPORTED` when listening for external/system broadcasts). Using `ContextCompat` avoids `NoSuchMethodError` on API < 26 while preventing `SecurityException` on `targetSdk >= 34`.
- **Legacy Note:** `LocalBroadcastManager` is **deprecated**—use Kotlin `SharedFlow`/`StateFlow` or repository streams for intra-app communication.
- **`goAsync()`:** `onReceive()` runs on the main thread (~10s ANR window); `goAsync()` moves execution off the main thread before `PendingResult.finish()`, **but still shares the short (~10s) broadcast timeout window**—enqueue `WorkManager` for anything longer or deferrable.

### Runtime Permissions
Dangerous permissions (Location, Camera, Microphone, Contacts, `POST_NOTIFICATIONS` on API 33+, granular media `READ_MEDIA_IMAGES`/`VIDEO` on API 33+, Selected Photos Access `READ_MEDIA_VISUAL_USER_SELECTED` on API 34+) are requested at runtime using `ActivityResultContracts.RequestPermission` / `RequestMultiplePermissions`:
1. Check `ContextCompat.checkSelfPermission(...)`.
2. If `shouldShowRequestPermissionRationale(...)` is `true`, show an educational UI explaining *why* before launching the system dialog.
3. Handle permanent denial gracefully by guiding the user to App Settings.

---

## 7. Content Providers & `FileProvider`

- **Purpose:** Encapsulates structured data behind `content://` URIs (`query()`, `insert()`, `update()`, `delete()`, `getType()`).
- **Routing & Observation:** `UriMatcher` maps URI patterns to route codes; `ContentResolver.notifyChange(uri, null)` notifies registered `ContentObserver`s.
- **Securing Providers:** Default `android:exported="false"` unless sharing across apps. If sharing specific files (e.g., photos or PDFs) with external apps, use **`androidx.core.content.FileProvider`** with `FLAG_GRANT_READ_URI_PERMISSION` instead of exposing `file://` URIs (which throw `FileUriExposedException` since Android 7.0 / API 24).
- **Legacy Note:** `CursorLoader` and `LoaderManager` are **deprecated**—use `ViewModel` + Room `Flow` / Paging 3 instead.

---

## 8. Intents, `PendingIntent` & Background Activity Launches

- **Explicit vs Implicit `Intent`:** Explicit specifies target `ComponentName`/`Class`; implicit specifies action/data/category resolved via `<intent-filter>`. Always check `resolveActivity` or handle `ActivityNotFoundException` for implicit external intents.
- **`PendingIntent` Mutability (API 31+ / 34+):**
  - Since Android 12 (API 31), every `PendingIntent` **must** specify either **`PendingIntent.FLAG_IMMUTABLE`** (recommended default—prevents malicious apps from mutating wrapped intent extras/actions) or `FLAG_MUTABLE` (only when the recipient must fill in extras, such as inline notification replies or Bubbles).
  - Android 14 (API 34) restricts creating mutable `PendingIntent`s with implicit `Intent`s (throws `IllegalArgumentException` on `targetSdk 34+`).
- **Background Activity Launch (BAL) Restrictions:**
  - Since Android 10 (API 29), apps generally cannot start an Activity from the background (with narrow exemptions such as `PendingIntent` from notifications or `SYSTEM_ALERT_WINDOW`).
  - Android 14 (API 34) and 15 tighten `PendingIntent` BAL opt-in (`ActivityOptions.setPendingIntentBackgroundActivityStartMode` / `MODE_BACKGROUND_ACTIVITY_START_DENIED` by default) so background creators cannot hijack foreground focus unexpectedly.

---

## 9. Binder IPC & AIDL

Android components across process boundaries communicate over the **Binder kernel driver** (`/dev/binder`):
- **Single-Copy `mmap`:** Data is copied once from sender user space into a kernel-managed `mmap` buffer mapped into the receiver process, with kernel-verified `Binder.getCallingUid()` / `Binder.getCallingPid()`.
- **1 MB Shared Transaction Buffer:** Every process shares a ~1 MB Binder buffer across **all concurrent** transactions (including `Intent` extras, `onSaveInstanceState` `Bundle`s, and AIDL calls). Exceeding it throws **`TransactionTooLargeException`**. Never pass `Bitmap`s or large lists in `Intent` extras or `Bundle`s—pass a URI, `ParcelFileDescriptor`, or database ID instead.
- **`Messenger` vs `AIDL`:**
  - `Messenger`: Simple single-threaded IPC backed by a `Handler` (queues messages sequentially).
  - `AIDL`: Defines multi-threaded cross-process interfaces with `in`/`out`/`inout` directional tags and `oneway` asynchronous calls; always link an `IBinder.DeathRecipient` to handle remote process crashes (`DeadObjectException`).

*(See [Android Binder IPC & ART Runtime Internals](../../../engineering/growth-and-internals/04_Android_Binder_IPC_and_ART_Internals.md) for the full kernel-level deep dive.)*

---

## 10. Memory Leaks & Real-World Production Scenarios

### Common Lifecycle Memory Leaks
1. **Static or Singleton holding an `Activity` `Context`:** Use `@ApplicationContext` for app-wide singletons.
2. **Non-static `Handler` / `Runnable` or `Animator` outliving `onDestroy()`:** Remove callbacks/cancel animators in `onStop()`/`onDestroy()`.
3. **Observing `LiveData`/`Flow` with Fragment `this` instead of `viewLifecycleOwner`:** Leaks detached Views and creates duplicate collectors.
4. **Uncancelled `CoroutineScope(Job())`:** Always prefer `viewModelScope` or `lifecycleScope` + `repeatOnLifecycle`.

### Real-World Interview Scenarios
1. **User rotates the screen mid-checkout, then puts the app in the background where the OS kills the process:**
   - *Rotation:* `ViewModel` survives in `ViewModelStore`; UI rebinds immediately.
   - *Process Death:* `ViewModel` is destroyed! Because the checkout draft/cart ID was saved in `SavedStateHandle` (and items persisted in Room), when the user returns from Recents, Android recreates the Activity, restores `SavedStateHandle`, and `CheckoutViewModel` reloads the cart cleanly without losing user input.
2. **App triggers a location-tracking Foreground Service from a background WorkManager job on Android 14:**
   - Fails with `ForegroundServiceStartNotAllowedException` (Android 12+ background restriction) or `SecurityException` (if `ACCESS_FINE_LOCATION`/`COARSE` wasn't granted yet or `android:foregroundServiceType="location"` + `FOREGROUND_SERVICE_LOCATION` are missing). Start tracking while the app is foregrounded, verify permissions first, or use `WorkManager` expedited/foreground jobs (or `JobScheduler` `setUserInitiated(true)` on API 34+) where appropriate.
3. **User denies `POST_NOTIFICATIONS` on Android 13+ or taps a notification while `MainActivity` is already open (`singleTop`):**
   - Handle `onNewIntent(intent)` by calling `setIntent(intent)` and routing the new deep link into your navigation state/controller so warm-start notification taps actually navigate.
