## **Interoperability (Views <-> Compose)**

### 35. How to host Android Views in Compose (`AndroidView` & `AndroidViewBinding`)?

**Answer:**
Use **`AndroidView`** for programmatic Views (e.g., `WebView`, `MapView`, Media3 `PlayerView`) or **`AndroidViewBinding`** for XML layouts via ViewBinding.
- **`factory`:** Runs **once** when the `AndroidView` enters composition—create and configure the `View` here.
- **`update`:** Runs after initial composition and on recompositions when captured state changes—avoid re-triggering expensive operations like `loadUrl(url)` if the URL hasn't changed!
- **`onReset` / `onRelease`:** Essential inside `LazyColumn` so Views can be recycled (`onReset`) instead of recreated, and cleaned up (`onRelease`) when permanently removed.

```kotlin
@Composable
fun WebViewComposable(url: String, modifier: Modifier = Modifier) {
    AndroidView(
        modifier = modifier,
        factory = { context ->
            WebView(context).apply {
                settings.javaScriptEnabled = true
            }
        },
        update = { webView ->
            // Track the last requested Compose URL rather than webView.url (which changes on redirects/links)
            if (webView.tag != url) {
                webView.tag = url
                webView.loadUrl(url)
            }
        },
        onRelease = { webView ->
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
> Pre-Compose UI `1.2`, `ComposeView` defaulted to `DisposeOnDetachedFromWindow` (which destroyed `remember` state on `RecyclerView` detach). Even in modern Compose UI `1.2+`, always configure an explicit **`ViewCompositionStrategy`** when hosting inside **Fragments** so composition is tied to `viewLifecycleOwner` rather than window attachment:
> - **In `Fragment` (`onCreateView`):** `ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed`
> - **In `RecyclerView` ViewHolder:** `ViewCompositionStrategy.DisposeOnDetachedFromWindowOrReleasedFromPool` (the default in modern Compose UI `1.2+`, explicit for clarity)

```xml
<!-- fragment_profile.xml -->
<androidx.compose.ui.platform.ComposeView
    android:id="@+id/compose_view"
    android:layout_width="match_parent"
    android:layout_height="wrap_content" />
```

```kotlin
// Inside Fragment.onViewCreated()
binding.composeView.apply {
    setViewCompositionStrategy(
        ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed
    )
    setContent {
        MyAppTheme {
            ProfileHeader()
        }
    }
}
```
