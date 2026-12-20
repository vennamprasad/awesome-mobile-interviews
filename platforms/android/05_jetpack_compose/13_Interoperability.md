## **Interoperability (Views <-> Compose)**

### 35. How to host Android Views in Compose (`AndroidView` & `AndroidViewBinding`)?

**Answer:**
Use **`AndroidView`** for programmatic Views (e.g., `WebView`, `MapView`, Media3 `PlayerView`) or **`AndroidViewBinding`** for XML layouts via ViewBinding.
- **`factory`** creates each View instance once on the UI thread. Configure instance-wide settings here.
- **`update`** runs after creation and can run again to apply current state. Keep it idempotent.
- **`onReset` and `onRelease`** are available in the reuse overload from Compose UI 1.4. A non-null `onReset` allows reuse in compatible containers. Clear transient state there. An update may come later. `onRelease` marks permanent release even when reuse is disabled.

This network example requires `android.permission.INTERNET`. It limits app-initiated loads to fixed HTTPS pages, leaves JavaScript disabled and uses a fresh WebView per instance. For external input, validate the parsed scheme and exact host before loading. Initial URL checks alone do not constrain redirects or subsequent navigation.

```kotlin
import android.webkit.WebView
import android.widget.FrameLayout
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView

enum class HelpPage(val url: String) {
    ANDROID("https://developer.android.com/"),
    KOTLIN("https://kotlinlang.org/")
}

@Composable
fun WebViewComposable(page: HelpPage, modifier: Modifier = Modifier) {
    AndroidView(
        modifier = modifier,
        factory = { context ->
            FrameLayout(context).apply {
                addView(WebView(context))
            }
        },
        onReset = null,
        update = { host ->
            if (host.tag != page) {
                host.tag = page
                (host.getChildAt(0) as WebView).loadUrl(page.url)
            }
        },
        onRelease = { host ->
            val webView = host.getChildAt(0) as WebView
            host.removeView(webView)
            webView.destroy()
        }
    )
}
```

---

### 36. How to embed Compose inside XML Views (`ComposeView` & `ViewCompositionStrategy`)?

**Answer:**
Use **`ComposeView`** in XML layouts or **`AbstractComposeView`** for custom reusable View components.

> [!IMPORTANT]
> **Preventing Memory & State Leaks in Fragments / `RecyclerView`:**
> For a Fragment’s view, use `ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed` so composition ends with the view lifecycle. Configure it before `setContent`. In a RecyclerView holder the current default, `DisposeOnDetachedFromWindowOrReleasedFromPool`, supports temporary detachments in the pool.

```xml
<!-- fragment_profile.xml -->
<androidx.compose.ui.platform.ComposeView
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/compose_view"
    android:layout_width="match_parent"
    android:layout_height="wrap_content" />
```

```kotlin
// In Fragment.onViewCreated(view, savedInstanceState), after super.
// The Fragment inflates fragment_profile.xml and defines MyAppTheme and ProfileHeader.
(view as androidx.compose.ui.platform.ComposeView).apply {
    setViewCompositionStrategy(
        androidx.compose.ui.platform.ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed
    )
    setContent {
        MyAppTheme {
            ProfileHeader()
        }
    }
}
```
