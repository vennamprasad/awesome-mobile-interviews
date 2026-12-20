# 🔔 Firebase Cloud Messaging (FCM) & Modern Push Architecture
> **Targeted for Senior, Staff, and Lead Android Engineers**  
> **Core Focus:** Android 13+ `POST_NOTIFICATIONS` Permission, Data vs. Notification Payloads, Foreground/Background/Killed State Behavior, Deep-Link PendingIntents, and WorkManager Offloading.

![Android](https://img.shields.io/badge/OS-Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Firebase](https://img.shields.io/badge/Firebase-FCM-FFCA28?style=for-the-badge&logo=firebase&logoColor=black)
![Jetpack Compose](https://img.shields.io/badge/Jetpack-Navigation-4285F4?style=for-the-badge&logo=jetpackcompose&logoColor=white)

---

## 📖 Table of Contents
- [1. FCM Architecture & Payload Matrix](#1-fcm-architecture--payload-matrix)
- [2. Android 13+ (API 33) Runtime Permission Flow](#2-android-13-api-33-runtime-permission-flow)
- [3. Implementing `FirebaseMessagingService`](#3-implementing-firebasemessagingservice)
- [4. Deep Linking into Jetpack Compose Destinations](#4-deep-linking-into-jetpack-compose-destinations)
- [5. Doze Mode, FCM Priority, and Quotas](#5-doze-mode-fcm-priority-and-quotas)
- [6. High-Reliability Data Message Processing with WorkManager](#6-high-reliability-data-message-processing-with-workmanager)
- [7. Interview Questions & Production Traps](#7-interview-questions--production-traps)

---

## 1. FCM Architecture & Payload Matrix

One of the most frequently failed interview topics is explaining how Android handles push messages depending on the payload structure and application state.

```mermaid
graph TD
    A[FCM Backend Payload] --> B{Payload Type?}
    B -->|notification payload only| C{App State?}
    C -->|Foreground| D[onMessageReceived called -> App builds custom UI]
    C -->|Background / Killed| E[OS System Tray handles directly; callback may not run]
    
    B -->|data payload only| F[onMessageReceived requested for custom handling across app states]
    
    B -->|Hybrid: notification + data| G{App State?}
    G -->|Foreground| D
    G -->|Background / Killed| H[System Tray shows notification -> Data payload placed in Launcher Intent Extras]
```

### Practical Payload and App-State Matrix

| Payload Type | App in Foreground | App in Background | App Killed / Force Stopped |
| :--- | :--- | :--- | :--- |
| **Notification Payload** (`{ "notification": { "title": "Hello" } }`) | Delivered to `onMessageReceived()` | Intercepted by OS System Tray. `onMessageReceived()` is **never** invoked. | Delivered to System Tray unless app was manually **Force Stopped** by user. |
| **Data Payload** (`{ "data": { "orderId": "123" } }`) | Delivered to `onMessageReceived()` | Usually delivered to `onMessageReceived()` for custom handling. | May wake the app process, subject to OS restrictions and force-stop state. |
| **Hybrid Payload** (`notification` + `data`) | Delivered to `onMessageReceived()` | OS displays system tray notification. Data is passed to target Activity via `intent.extras` **only after user taps the notification**. | Same as Background. |

> [!IMPORTANT]
> Pure Data messages are useful for custom handling and silent synchronization, but FCM is not exactly-once delivery. A service should handle duplicate, delayed, missing, and deleted-message conditions.

---

## 2. Android 13+ (API 33) Runtime Permission Flow

Starting with Android 13 (API 33), notifications require explicit runtime user consent (`Manifest.permission.POST_NOTIFICATIONS`).

```kotlin
package com.example.notification.permission

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.ContextCompat

@Composable
fun RequestNotificationPermission(
    onPermissionGranted: () -> Unit,
    onPermissionDenied: () -> Unit
) {
    val context = LocalContext.current

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        if (isGranted) onPermissionGranted() else onPermissionDenied()
    }

    LaunchedEffect(Unit) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            val status = ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.POST_NOTIFICATIONS
            )
            if (status != PackageManager.PERMISSION_GRANTED) {
                permissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
            } else {
                onPermissionGranted()
            }
        } else {
            onPermissionGranted()
        }
    }
}
```

---

## 3. Implementing `FirebaseMessagingService`

```kotlin
package com.example.notification.service

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.media.RingtoneManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.work.Constraints
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.workDataOf
import com.example.MainActivity
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class AppFirebaseMessagingService : FirebaseMessagingService() {

    override fun onNewToken(token: String) {
        super.onNewToken(token)
        // Delegate token upload to WorkManager so network/retry outlives the Service lifecycle
        val request = OneTimeWorkRequestBuilder<SyncFcmTokenWorker>()
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
            .setInputData(workDataOf("fcm_token" to token))
            .build()
        WorkManager.getInstance(applicationContext).enqueueUniqueWork(
            "sync_fcm_token",
            ExistingWorkPolicy.REPLACE,
            request
        )
    }

    override fun onMessageReceived(remoteMessage: RemoteMessage) {
        super.onMessageReceived(remoteMessage)

        // 1. Check if message contains a Data payload
        if (remoteMessage.data.isNotEmpty()) {
            val orderId = remoteMessage.data["order_id"]
            val title = remoteMessage.data["title"] ?: "Order Update"
            val message = remoteMessage.data["body"] ?: "Your ride status has changed"

            showNotification(title, message, orderId)
        }
    }

    private fun showNotification(title: String, messageBody: String, orderId: String?) {
        val channelId = "orders_channel"

        // Build Intent with Deep Link routing parameters
        val intent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP
            putExtra("EXTRA_NAV_DESTINATION", "order_details")
            putExtra("EXTRA_ORDER_ID", orderId)
        }

        val pendingIntent = PendingIntent.getActivity(
            this,
            orderId?.hashCode() ?: 0,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        // Note: On Android 8.0+ (API 26+), sound and priority are controlled by the NotificationChannel once created
        val soundUri = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION)
        val notificationBuilder = NotificationCompat.Builder(this, channelId)
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setContentTitle(title)
            .setContentText(messageBody)
            .setAutoCancel(true)
            .setSound(soundUri)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setContentIntent(pendingIntent)

        val notificationManager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager

        // Create Channel for Android 8.0 (API 26+)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                channelId,
                "Ride & Order Notifications",
                NotificationManager.IMPORTANCE_HIGH
            )
            notificationManager.createNotificationChannel(channel)
        }

        notificationManager.notify(orderId?.hashCode() ?: 1, notificationBuilder.build())
    }
}
```

---

## 4. Deep Linking into Jetpack Compose Destinations

When the user taps the notification, the system opens `MainActivity`. We extract the arguments and route the Jetpack Compose `NavController` directly to the target screen.

```kotlin
package com.example.ui

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.NavHostController
import androidx.navigation.compose.rememberNavController
import kotlinx.coroutines.flow.MutableStateFlow

class MainActivity : ComponentActivity() {
    private val latestIntent = MutableStateFlow<Intent?>(null)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Guard against re-triggering deep links on configuration changes (rotation)
        if (savedInstanceState == null) {
            latestIntent.value = intent
        }

        setContent {
            val navController = rememberNavController()
            val pendingIntent by latestIntent.collectAsStateWithLifecycle()

            // Handles both cold-start (onCreate) and warm-start (onNewIntent) notification taps
            LaunchedEffect(pendingIntent) {
                pendingIntent?.let {
                    handleNotificationIntent(it, navController)
                    latestIntent.value = null
                }
            }

            AppNavHost(navController = navController)
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        latestIntent.value = intent
    }

    private fun handleNotificationIntent(intent: Intent, navController: NavHostController) {
        val destination = intent.getStringExtra("EXTRA_NAV_DESTINATION")
        val orderId = intent.getStringExtra("EXTRA_ORDER_ID")

        if (destination == "order_details" && orderId != null) {
            navController.navigate("orders/$orderId")
        }
    }
}
```

---

## 5. Doze Mode, FCM Priority, and Quotas

To protect battery life, Android places devices into **Doze Mode** when unplugged, stationary, and screen-off:

```mermaid
graph LR
    A[Normal Device Mode] -->|Screen Off & Stationary| B[Light Doze: Network gates close]
    B -->|Extended Duration| C[Deep Doze: Alarms & JobScheduler suspended]
    C -->|Maintenance Window| D[Brief sync burst every X hours]
```

### FCM HTTP v1 API & Priority (`NORMAL` vs `HIGH`)

> **Legacy API Shutdown Notice:** Google shut down the legacy FCM HTTP and XMPP APIs in 2024. Backends must send messages via the **FCM HTTP v1 API** (`https://fcm.googleapis.com/v1/projects/{project_id}/messages:send`) using short-lived **OAuth 2.0 Bearer tokens** from a Service Account (or the Firebase Admin SDK) and platform-nested JSON:
> ```json
> {
>   "message": {
>     "token": "<device_fcm_token>",
>     "android": { "priority": "HIGH" },
>     "data": { "order_id": "123" }
>   }
> }
> ```

- **Normal Priority (`"android": { "priority": "NORMAL" }`):** FCM messages are delayed during Doze mode until the next maintenance window.
- **High Priority (`"android": { "priority": "HIGH" }`):** Bypasses Doze mode immediately for time-sensitive alerts (messages, incoming calls).
- **High-Priority Quota:** Android monitors whether high-priority data messages result in user-visible notifications; abusing high priority for silent background sync causes the OS to deprioritize future messages to Normal priority.

---

## 6. High-Reliability Data Message Processing with WorkManager

If an FCM data message requires syncing data (e.g. downloading a batch of encrypted messages or syncing large databases), never perform long network tasks inside `onMessageReceived()`. The OS gives you only **~20 seconds** before terminating the background execution slot.

```kotlin
override fun onMessageReceived(remoteMessage: RemoteMessage) {
    super.onMessageReceived(remoteMessage)

    if (remoteMessage.data["requires_sync"] == "true") {
        val syncRequest = OneTimeWorkRequestBuilder<SyncDatabaseWorker>()
            .setExpedited(OutOfQuotaPolicy.RUN_AS_NON_EXPEDITED_WORK_REQUEST)
            .build()

        WorkManager.getInstance(applicationContext).enqueue(syncRequest)
    }
}
```

---

## 7. Interview Questions & Production Traps

### Q1. What causes `onNewToken` to be called, and why must the token be sent to your backend?
**Answer:**  
`onNewToken` is invoked when:
1. The app is installed on a new device or restored from backup.
2. The user clears application data in system settings.
3. Firebase periodically rotates underlying security credentials.  
FCM device tokens are unique addresses identifying a specific app instance on a specific device. If your backend holds a stale token, push delivery attempts will fail with `UNREGISTERED` errors.

### Q2. Why did my FCM notification not display when the app was in the background?
**Answer:**  
Common causes in production:
1. **Hybrid Payload with launcher defaults:** If the payload contains `"notification"`, Android's system tray handles it directly and uses default launcher intent unless a `click_action` matching an intent-filter is specified.
2. **Missing Notification Channel (Android 8.0+):** If the notification is built without assigning a valid `NotificationChannel`, Android drops the notification silently.
3. **Missing `POST_NOTIFICATIONS` Permission (Android 13+):** If the user denied notification permission, the OS suppresses display.
4. **App Force-Stopped:** If the user swiped the app away from recent tasks on heavily customized OEM ROMs (e.g. Xiaomi MIUI / Huawei EMUI), the app is placed in a "stopped" state. Android prohibits broadcast delivery to stopped apps until the user manually taps the app icon again.
