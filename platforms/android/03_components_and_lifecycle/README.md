# 🧩 Android Fundamentals & Core Components

> **Master the fundamental building blocks of the Android OS: Activities, Fragments, Services, Broadcast Receivers, Content Providers, Lifecycle State Restoration, and Binder IPC.**

![Android](https://img.shields.io/badge/Android-Components-3DDC84?style=for-the-badge&logo=android)
![Lifecycle](https://img.shields.io/badge/Lifecycle-Core_OS-blue?style=for-the-badge)
![IPC](https://img.shields.io/badge/IPC-Binder_&_Intents-orange?style=for-the-badge)

---

## 📖 Chapter Index

- **[Android Components & Lifecycle Deep Dive](./01_components_lifecycle.md)**
  - **1. Activities & Fragment Lifecycles:** Activity transitions (`onCreate`, `onStart`, `onResume`, `onPause`, `onStop`, `onRestart`, `onDestroy`), Fragment vs Fragment View lifecycle (`viewLifecycleOwner`), and configuration changes vs process death (`onSaveInstanceState`, `SavedStateHandle`).
  - **2. Services & Background Limits:** Foreground services (Android 12+ background launch bans, Android 14 `foregroundServiceType`, Android 15 `dataSync`/`mediaProcessing` timeouts), Bound services (`IBinder`, `ServiceConnection`), and `WorkManager`.
  - **3. Broadcast Receivers:** Static vs dynamic receivers, Android 8+ implicit broadcast limits, and Android 13+ `RECEIVER_EXPORTED` / `RECEIVER_NOT_EXPORTED`.
  - **4. Content Providers:** `UriMatcher`, `ContentResolver`, `ContentObserver`, `FileProvider`, permissions, and legacy `Loader` deprecation.
  - **5. Manifest, Tasks, Deep Links, Permissions & IPC:** `android:exported`, launch modes, `PendingIntent` mutability flags, Deep Links vs App Links, Runtime Permissions, Background Activity Launch (BAL) restrictions, Binder & AIDL (`TransactionTooLargeException`), and real-world scenarios.

---

## 💡 Quick Architectural Rule of Thumb

| Component | Primary Purpose | Lifecycle Tied To | Modern Guidance |
| :--- | :--- | :--- | :--- |
| **Activity** | UI Window & OS Entry Point | User focus / Task back stack | Single-Activity Architecture + Compose Navigation |
| **Foreground Service** | Continuous user-perceived task (playback, navigation, ongoing call) | Ongoing notification + typed FGS declaration | Typed Foreground Service (`mediaPlayback`, `location`, `phoneCall`), `WorkManager.setExpedited()`, or `JobScheduler` User-Initiated Data Transfer (`setUserInitiated(true)`) |
| **Background Work** | Deferrable, guaranteed work (sync, uploads) | OS Battery & Constraints | `WorkManager` (`CoroutineWorker`) |
| **Broadcast Receiver** | React to system/app broadcasts | Brief execution window (`onReceive` on main thread) | Dynamic receivers with `RECEIVER_NOT_EXPORTED`; Kotlin Flow/repositories for in-app events |
| **Content Provider** | Inter-process data/file sharing | Process lifecycle / Caller grants | `FileProvider` for file URIs; Room + REST APIs for internal app data |
