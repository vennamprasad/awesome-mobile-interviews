# 🧩 Android Fundamentals & Core Components

> **Master the fundamental building blocks of the Android OS: Activities, Fragments, Services, Broadcast Receivers, Content Providers, Lifecycle State Restoration, and Binder IPC.**

![Android](https://img.shields.io/badge/Android-Components-3DDC84?style=for-the-badge&logo=android)
![Lifecycle](https://img.shields.io/badge/Lifecycle-Core_OS-blue?style=for-the-badge)
![IPC](https://img.shields.io/badge/IPC-Binder_&_Intents-orange?style=for-the-badge)

---

## 📖 Chapter Index

- **[Android Components & Lifecycle Deep Dive](./01_components_lifecycle.md)**
  - **1. Activities & Fragment Lifecycles:** Activity transitions (`onCreate`, `onStart`, `onResume`, `onPause`, `onStop`, `onRestart`, `onDestroy`), Fragment vs Fragment View lifecycle (`viewLifecycleOwner`), and configuration changes vs process death (`onSaveInstanceState`, `SavedStateHandle`).
  - **2. Services & Background Limits:** Foreground service rules by target SDK, including Android 12 background start restrictions, Android 14 types and Android 15 time budgets. Bound services, `IBinder` and WorkManager.
  - **3. Broadcast Receivers:** Static vs dynamic receivers, Android 8+ implicit broadcast limits, and Android 13+ `RECEIVER_EXPORTED` / `RECEIVER_NOT_EXPORTED`.
  - **4. Content Providers:** `UriMatcher`, `ContentResolver`, `ContentObserver`, `FileProvider`, permissions, and legacy `Loader` deprecation.
  - **5. Manifest, Tasks, Deep Links, Permissions & IPC:** `android:exported`, launch modes, `PendingIntent` mutability flags, Deep Links vs App Links, Runtime Permissions, Background Activity Launch (BAL) restrictions, Binder & AIDL (`TransactionTooLargeException`), and real-world scenarios.

---

## 💡 Quick Architectural Rule of Thumb

| Component | Primary Purpose | Lifecycle Tied To | Modern Guidance |
| :--- | :--- | :--- | :--- |
| **Activity** | UI window and OS entry point | Visibility, lifecycle state and task history | Single-activity architecture with Compose Navigation |
| **Foreground Service** | Ongoing user-visible work such as playback or navigation | Service lifecycle, notification and applicable type limits | Use an eligible type such as `mediaPlayback` or `location`. For long user-initiated transfers consider a user-initiated data transfer job on API 34+. |
| **Background Work** | Persistent, deferrable work such as sync | Constraints, quotas and cancellation | Use WorkManager. For eligible urgent work, call `setExpedited(OutOfQuotaPolicy)` on the work request builder. |
| **Broadcast Receiver** | Respond to broadcasts | Brief execution window, main thread by default | Use `RECEIVER_NOT_EXPORTED` for app-only broadcasts. Check sender requirements for external broadcasts. |
| **Content Provider** | Inter-process data or file sharing | Provider process and caller grants | Share files through `FileProvider` content URIs with temporary grants. |
