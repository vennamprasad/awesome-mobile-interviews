# Restrict Screenshot & Screen Recording — Complete Guide

> [!NOTE]
> Implementation examples, edge cases, Compose support, and interview talking points for Android apps handling sensitive data.

| Badge | Type |
| :--- | :--- |
| `FLAG_SECURE` | Core API |
| `Jetpack Compose` | UI Toolkit |
| `PCI DSS` | Compliance |
| `OWASP M9 (2024)` | Security Standard |
| `Sensitive Data` | Security Context |

---

## 01 — How it works

### 🔒 FLAG_SECURE — The Core API
*   A **WindowManager flag** that marks a window as containing sensitive content.
*   On supported standard capture paths, the system may omit the window's content from screenshots and Recent Apps thumbnails.
*   Reduces capture by supported screen-recording paths; behavior varies by OS version and capture method.
*   Applies at the **window level** — works for entire Activity or specific Compose screens.

### ⚠️ What It Does NOT Do
*   **Cannot prevent** a second camera pointing at the screen.
*   **Cannot detect** hardware HDMI capture cards.
*   Does not block screenshots on **rooted devices** (root can bypass FLAG_SECURE).
*   Does not block recording if the **kernel is compromised**.
*   Only covers **your app's windows**, not overlays from other apps.

> [!TIP]
> **Key mental model:** `FLAG_SECURE` asks Android to restrict screenshots and display on non-secure outputs for that window. It is a useful layer, not a guarantee against every capture method.

---

## 02 — Implementation Methods

### Method 1 — Entire Activity (Simplest)
Apply in `onCreate()` before `setContentView()`. Secures all screens in this Activity.

**Best for:** Activities whose screens consistently display sensitive content, such as payment, account, or transaction details.

```kotlin
class MainActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // ✅ Must be called BEFORE setContentView()
        // This secures the entire window immediately
        window.setFlags(
            WindowManager.LayoutParams.FLAG_SECURE,
            WindowManager.LayoutParams.FLAG_SECURE
        )

        setContentView(R.layout.activity_main)
    }

    // To remove it later (e.g., for non-sensitive screens)
    fun disableScreenSecurity() {
        window.clearFlags(
            WindowManager.LayoutParams.FLAG_SECURE
        )
    }
}
```

### Method 2 — Toggling Based on Destination (Navigation-Aware)
**Kotlin · SecurityAwareActivity.kt**
```kotlin
// Define which screens require protection
val secureDestinations = setOf(
    R.id.paymentFragment,
    R.id.accountDetailsFragment,
    R.id.transactionHistoryFragment,
    R.id.cardDetailsFragment
)

// In Activity, listen to nav destination changes
navController.addOnDestinationChangedListener { _, destination, _ ->
    if (destination.id in secureDestinations) {
        window.setFlags(
            WindowManager.LayoutParams.FLAG_SECURE,
            WindowManager.LayoutParams.FLAG_SECURE
        )
    } else {
        window.clearFlags(
            WindowManager.LayoutParams.FLAG_SECURE
        )
    }
}
```

### Method 3 — Jetpack Compose (Per-Screen)
Wrap any sensitive Compose screen with this. `FLAG_SECURE` is set when screen appears and automatically CLEARED when it leaves composition.

**Kotlin · SecureScreen.kt**
```kotlin
/**
 * Wrap any sensitive Compose screen with this.
 * FLAG_SECURE is set when screen appears and
 * automatically CLEARED when it leaves composition.
 */
@Composable
fun SecureScreen(content: @Composable () -> Unit) {
    val context = LocalContext.current

    DisposableEffect(Unit) {
        val activity = context.findActivity()
        activity?.window?.setFlags(
            WindowManager.LayoutParams.FLAG_SECURE,
            WindowManager.LayoutParams.FLAG_SECURE
        )

        onDispose {
            // ✅ Auto-cleared when composable leaves the tree
            activity?.window?.clearFlags(
                WindowManager.LayoutParams.FLAG_SECURE
            )
        }
    }

    content()
}

// Extension — find Activity from Context
fun Context.findActivity(): Activity? {
    var ctx = this
    while (ctx is ContextWrapper) {
        if (ctx is Activity) return ctx
        ctx = ctx.baseContext
    }
    return null
}
```

**Usage Example:**
```kotlin
@Composable
fun PaymentScreen() {
    SecureScreen {
        // Your payment UI here — fully protected
        Column {
            Text("Card: **** **** **** 4242")
            Text("Balance: ₹1,24,500")
            PaymentButton()
        }
    }
}
```

### Method 4 — ViewModel-Driven Security State
Cleaner pattern — let ViewModel control security state, not the UI layer directly.

```kotlin
class ScreenSecurityViewModel : ViewModel() {

    private val _isSecure = MutableStateFlow(false)
    val isSecure: StateFlow<Boolean> = _isSecure.asStateFlow()

    fun enableSecurity()  { _isSecure.value = true  }
    fun disableSecurity() { _isSecure.value = false }
}

// In your Composable screen
@Composable
fun AccountScreen(viewModel: AccountViewModel = hiltViewModel()) {

    val isSecure by viewModel.isSecure.collectAsStateWithLifecycle()

    LaunchedEffect(Unit) { viewModel.enableSecurity() }

    if (isSecure) {
        SecureScreen { AccountContent(viewModel) }
    } else {
        AccountContent(viewModel)
    }
}
```

---

## 03 — Screenshot and Screen-Recording Notifications

Android 14 (API 34) provides a screenshot callback. It notifies the app after a supported screenshot action; it does not detect screen recording or prevent capture. Android 15 (API 35) adds a screen-recording callback that reports whether content from the app's UID is visible in a recording. Neither callback stops recording, identifies the recorder, or covers every capture path.

### Android 15 Screen-Recording Callback

Register and remove the callback with the owning window's lifecycle. Check current SDK documentation and guard calls on older OS versions.

```kotlin
import android.os.Build
import android.view.WindowManager
import androidx.annotation.RequiresApi
import java.util.concurrent.Executor
import java.util.function.Consumer

@RequiresApi(Build.VERSION_CODES.VANILLA_ICE_CREAM)
class ScreenRecordingDetector(
    private val windowManager: WindowManager,
    private val executor: Executor,
    private val onRecordingChanged: (Boolean) -> Unit
) {
    private val callback = Consumer<Int> { state ->
        onRecordingChanged(
            state == WindowManager.SCREEN_RECORDING_STATE_VISIBLE
        )
    }

    fun start() {
        val initialState = windowManager.addScreenRecordingCallback(executor, callback)
        callback.accept(initialState)
    }

    fun stop() {
        windowManager.removeScreenRecordingCallback(callback)
    }
}
```

The Android 14 `Activity.ScreenCaptureCallback` is for screenshot notifications, not the Android 15 screen-recording state callback. Treat both as awareness signals; use `FLAG_SECURE` where appropriate to reduce capture through standard system paths.

**When Recording is Detected — Do This:**
*   ✅ Blur or hide sensitive data on screen
*   ✅ Show a security warning overlay
*   ✅ Pause video or financial data display
*   ✅ Log the event server-side for audit
*   ✅ For high-security: terminate the session

**Limitations:**
*   ❌ A callback does not **stop** a recording or identify the recorder.
*   ❌ There is no universal callback for every OS version or capture path.
*   ❌ App controls cannot guarantee protection on compromised devices or against external cameras and capture hardware.

---

## 04 — Protection Comparison

| Scenario | Platform behavior and limits |
| :--- | :--- |
| Screenshot | `FLAG_SECURE` reduces capture through standard system paths; Android 14 screenshot callbacks notify after supported screenshot actions. |
| Screen recording | Android 15 callbacks report whether app content is visible in a recording; they do not stop it. |
| Older or unsupported capture paths | No universal app callback covers every OS version, recorder, or capture method. |
| Compromised devices or external cameras | App-level controls cannot guarantee prevention; use layered controls appropriate to the threat model. |

---

## 05 — Edge Cases & Gotchas

### ⚡ Timing Issue
If you call `setFlags()` **after** `setContentView()` there can be a brief flash where content is visible. Always set the flag **before** `setContentView()`.

> **Rule:** FLAG_SECURE → setContentView → UI setup

### 🪟 Dialog Windows
Dialogs are separate windows. If you show a dialog with card info, you need to apply `FLAG_SECURE` to **the dialog's window** separately, not just the Activity.

```kotlin
val dialog = AlertDialog.Builder(context).create()
dialog.show()
// Apply AFTER show() — dialog window now exists
dialog.window?.setFlags(
    WindowManager.LayoutParams.FLAG_SECURE,
    WindowManager.LayoutParams.FLAG_SECURE
)
```

### 🧪 UI Testing & Screenshots in CI
`FLAG_SECURE` blocks Espresso screenshot capture and UI testing tools. You need to **disable it in debug builds** for testing.

```kotlin
if (!BuildConfig.DEBUG) {
    window.setFlags(
        WindowManager.LayoutParams.FLAG_SECURE,
        WindowManager.LayoutParams.FLAG_SECURE
    )
}
```

### 🔗 Compose Bottom Sheet / Dialog
Compose ModalBottomSheet and Dialog create their own window. Use a custom `SecureDialog` composable that applies the flag to the dialog's window context.

```kotlin
@Composable
fun SecureDialog(
    onDismiss: () -> Unit,
    content: @Composable () -> Unit
) {
    Dialog(onDismissRequest = onDismiss) {
        val dialogWindow = (LocalView.current.parent as? DialogWindowProvider)?.window
        SideEffect {
            dialogWindow?.setFlags(
                WindowManager.LayoutParams.FLAG_SECURE,
                WindowManager.LayoutParams.FLAG_SECURE
            )
        }
        content()
    }
}
```

---

## 06 — Recommended Decision Flow

1.  **Does the app display sensitive data?**
    *   → Apply `FLAG_SECURE` to the relevant screens or windows, while considering accessibility, support, and product requirements.
2.  **Selective Sensitive Screens?**
    *   → Payment, Account, Card Details, Transaction History → `SecureScreen` wrapper in Compose or `SecureFragment` in View system.
3.  **Custom Dialogs Showing Card Data?**
    *   → Apply `FLAG_SECURE` specifically to `dialog.window` after `dialog.show()`.
4.  **Need screen-capture awareness?**
    *   → Where supported, use platform-provided capture callbacks to react to capture; detection supplements rather than replaces other controls.
5.  **Debug Build?**
    *   → Conditionally disable in `BuildConfig.DEBUG` for UI testing and screenshot generation in CI/CD.

---

## 07 — Interview Q & A

### Q: How do you prevent screenshots in an Android banking app?
**A:** "I use `WindowManager.LayoutParams.FLAG_SECURE` for content that should not appear in screenshots or non-secure displays. In Compose I scope the flag to sensitive screens with a `DisposableEffect` and clear it when the screen leaves. Where supported, I also use the platform screen-capture callback to react to recording, while recognizing that detection is not a complete prevention mechanism. I handle dialogs separately and configure test builds so UI automation can capture screens."

### Q: Can FLAG_SECURE be bypassed? How do you defend against that?
**A:** "Yes — compromised devices and privileged capture tools may bypass `FLAG_SECURE`. My defense is **layered**: use the flag to reduce ordinary capture, treat integrity checks such as Play Integrity as risk signals, and require server-side authorization for sensitive transactions. No client-side control should be the only protection."

### Q: How do you apply screen security selectively in a Compose-only app?
**A:** "I create a `SecureScreen` composable using `DisposableEffect(Unit)`. In the effect I get the Activity via a `findActivity()` Context extension and call `window.setFlags(FLAG_SECURE)`. In the `onDispose` lambda I clear the flag. This means the flag is set exactly while the composable is in the composition tree and automatically removed when it leaves. It's reusable, testable, and lifecycle-safe. For dialogs and `ModalBottomSheet` I handle their separate window context with `SideEffect`."

### Q: Which compliance standards require screenshot prevention?
**A:** "Requirements depend on the data, product, jurisdiction, and applicable standard. Review current OWASP MASVS/MSTG guidance and regulatory requirements with the organization's security and compliance teams; use screenshot prevention as one control where it fits the threat model."
