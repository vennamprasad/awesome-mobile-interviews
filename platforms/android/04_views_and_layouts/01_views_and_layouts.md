# 🖼️ Android Views, Layouts & Rendering Internals Guide
> **Targeted for Junior – Senior Android Developer Roles**
> **Topic:** View system fundamentals, Measure/Layout/Draw passes, `RecyclerView` recycling, touch dispatch, memory leak prevention, and View–Compose interoperability.

![UI](https://img.shields.io/badge/Topic-User_Interface-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Layouts](https://img.shields.io/badge/Focus-Layouts-orange?style=for-the-badge)
![Views](https://img.shields.io/badge/Type-Views-blue?style=for-the-badge)

---

## 📖 Table of Contents
- [1. `View`, `ViewGroup`, `LayoutInflater` & Binding](#1-view-viewgroup-layoutinflater--binding)
- [2. Layout Performance, `ConstraintLayout` & Overdraw](#2-layout-performance-constraintlayout--overdraw)
- [3. Measure, Layout & Draw Pipeline (`MeasureSpec`)](#3-measure-layout--draw-pipeline-measurespec)
- [4. `RecyclerView` Recycling Internals & `DiffUtil` / `ListAdapter`](#4-recyclerview-recycling-internals--diffutil--listadapter)
- [5. Touch Event Dispatch & Nested Scrolling](#5-touch-event-dispatch--nested-scrolling)
- [6. Multi-Screen Support, Themes & Memory Leaks](#6-multi-screen-support-themes--memory-leaks)
- [7. View–Compose Interoperability & Incremental Migration](#7-viewcompose-interoperability--incremental-migration)

---

## 1. `View`, `ViewGroup`, `LayoutInflater` & Binding

- **`View`:** Base class for all interactive UI widgets (`TextView`, `Button`, `ImageView`) occupying a rectangular area on screen and handling drawing and events.
- **`ViewGroup`** is a View that contains and arranges children. Containers such as `FrameLayout` can also draw backgrounds.
- **`LayoutInflater`** creates a view hierarchy from compiled XML. Factories can customize view creation. Generated view binding classes can inflate a layout or bind an existing hierarchy.

### `findViewById` vs View Binding vs Data Binding
| Approach | Null-Safe? | Type-Safe? | Build Impact | Status |
| :--- | :---: | :---: | :--- | :--- |
| **`findViewById`** | No | No | None | Legacy / low-level |
| **View Binding** | Missing views across variants are nullable | Typed references | No annotation processing | Use for direct view access |
| **Data Binding** | Check nullable data and views | Generated bindings | Uses annotation processing | Useful for layout expressions and two-way binding |

> **Fragment Memory Leak Rule:** In Fragments using `ViewBinding`, store `private var _binding: FragmentHomeBinding? = null`, assign it in `onCreateView()`, and set `_binding = null` in **`onDestroyView()`** so detached view trees can be garbage collected while the Fragment sits on the back stack.

---

## 2. Layout Performance, `ConstraintLayout` & Overdraw

### `ConstraintLayout` vs `LinearLayout` / `RelativeLayout`
- **`ConstraintLayout`** can reduce nesting by positioning children with constraints, chains, barriers, guidelines and dimension ratios.
- **Repeated measurement** can occur with weighted `LinearLayout` children and `RelativeLayout`. Nesting can compound the work. Profile the actual hierarchy before estimating its cost.
- **XML Optimization Tags:**
  - **`<merge>`** avoids a redundant wrapper by adding its children directly to the including parent. Check that the children’s layout parameters suit that parent.
  - **`ViewStub`** is a lightweight placeholder. Calling `inflate()` or setting visibility to `VISIBLE` or `INVISIBLE` replaces the stub with the inflated layout.

### Overdraw & GPU Rendering
**Overdraw** happens when the GPU paints the same screen pixel multiple times in a single frame (e.g., opaque window background + parent `LinearLayout` background + card background + text).
- **Fix:** Remove redundant `android:background` attributes (especially window backgrounds covered by full-screen opaque layouts), use `canvas.clipRect()` in custom views, and inspect using **Developer Options -> Debug GPU Overdraw** and **Profile HWUI Rendering**.

---

## 3. Measure, Layout & Draw Pipeline (`MeasureSpec`)

A full traversal can follow this sequence. A redraw can reuse existing measurements and positions. The times shown are approximate refresh intervals.

```mermaid
flowchart LR
    V["Choreographer VSYNC (16.6ms @ 60Hz / 8.3ms @ 120Hz)"] --> M["1. Measure Pass<br/>measure() -> onMeasure(widthSpec, heightSpec)"]
    M --> L["2. Layout Pass<br/>layout() -> onLayout(changed, l, t, r, b)"]
    L --> D["3. Draw Pass<br/>draw() -> onDraw(canvas) + dispatchDraw()"]
```

### `MeasureSpec` Modes
A 32-bit packed `Int` combining a 2-bit **mode** and 30-bit **size** passed from parent to child in `onMeasure(widthMeasureSpec, heightMeasureSpec)`:
- **`EXACTLY`** requires the supplied size. A fixed child dimension typically yields this mode.
- **`AT_MOST`** sets an upper bound. A parent can use it for `wrap_content` or even `match_parent` when its own size is bounded but undetermined.
- **`UNSPECIFIED`** imposes no size constraint on that axis. A scrolling parent can use it to measure content.

### Custom View Measurement & State Saving
```kotlin
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.util.AttributeSet
import android.view.View
import kotlin.math.roundToInt

class BadgeView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
    defStyleAttr: Int = 0
) : View(context, attrs, defStyleAttr) {

    // Pre-allocate Paint/Rect objects outside onDraw() to avoid GC jank!
    private val bgPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.RED }

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        val diameter = (48f * resources.displayMetrics.density).roundToInt()
        val desiredWidth = maxOf(suggestedMinimumWidth, diameter + paddingLeft + paddingRight)
        val desiredHeight = maxOf(suggestedMinimumHeight, diameter + paddingTop + paddingBottom)
        setMeasuredDimension(
            resolveSize(desiredWidth, widthMeasureSpec),
            resolveSize(desiredHeight, heightMeasureSpec)
        )
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val contentWidth = width - paddingLeft - paddingRight
        val contentHeight = height - paddingTop - paddingBottom
        if (contentWidth <= 0 || contentHeight <= 0) return
        val radius = minOf(contentWidth, contentHeight) / 2f
        canvas.drawCircle(
            paddingLeft + contentWidth / 2f,
            paddingTop + contentHeight / 2f,
            radius,
            bgPaint
        )
    }
}
```
- **Updating a custom view** — Call `invalidate()` when appearance changes to schedule a redraw. If the desired size or layout changes, also call `requestLayout()` so the parent can measure and position children again.
- **Custom view state** — Give the view a stable, unique ID and keep state saving enabled. For additional UI state, save the superclass state in a `View.BaseSavedState` subclass, parcel the extra fields and pass the parent state back to `super.onRestoreInstanceState`. Restoration depends on the host restoring the hierarchy. Persist durable data separately.

---

## 4. `RecyclerView` Recycling Internals & `DiffUtil` / `ListAdapter`

### How RecyclerView finds a holder
The following summarizes AndroidX implementation details for a typical request. Layout phase, item validity, stable IDs and prefetch can change which steps run.
1. **Scrap** holds views available for reuse during layout. Pre-layout can consult changed scrap first.
2. **Position and identity lookup** can check attached scrap, hidden children and cached holders. A holder may need rebinding if updated or invalid. Stable IDs provide another lookup path when enabled.
3. **`ViewCacheExtension`:** Optional developer-provided custom cache.
4. **`RecycledViewPool`** groups reusable holders by view type. A pooled holder normally needs binding for its new item. Share a pool only if the same type codes represent compatible holders across adapters. If no holder is available, RecyclerView can request a new one.

### `DiffUtil`, `ListAdapter`, `AsyncListDiffer` & Stable IDs
- Prefer specific update notifications. `notifyDataSetChanged()` forces visible items to be rebound and laid out again. Stable IDs can help RecyclerView infer some structural changes.
- **`DiffUtil`** uses Myers’s algorithm for minimal insertions and removals. Expected time is $O(N + D^2)$ for total list size $N$ and edit length $D$. Detecting moves adds work proportional to additions times removals. Run large diffs off the main thread.
- **`ListAdapter` and `AsyncListDiffer`** compute diffs between distinct non-null lists in the background and dispatch updates on the main thread by default. Submit new snapshots and keep compared fields unchanged while in use. Initial insertion and clearing can skip diffing.
- **Stable IDs (`setHasStableIds(true)` + `getItemId(position)`):** Allows `RecyclerView` to track item identity across structural changes (note: `ListAdapter` with `DiffUtil` already handles stable animations well without needing `hasStableIds`, and mixing both incorrectly can confuse animations).

---

## 5. Touch Event Dispatch & Nested Scrolling

This diagram follows a single-pointer `ACTION_DOWN` through a typical parent. The parent can try another eligible child if the first declines. For an enabled View with a touch listener, the listener gets the first chance to consume the event before `onTouchEvent`.

```mermaid
flowchart TD
    A["Activity.dispatchTouchEvent(ev)"] --> B["Root ViewGroup.dispatchTouchEvent(ev)"]
    B --> C{"onInterceptTouchEvent(ev)?"}
    C -->|"Yes"| D["Parent handles DOWN or declines"]
    C -->|"No"| E{"Eligible child left?"}
    E -->|"No"| D
    E -->|"Yes"| F{"Child dispatch consumes DOWN?"}
    F -->|"No"| E
    F -->|"Yes"| G["Child becomes touch target until UP or CANCEL"]
```

### Key Touch Dispatch Rules
- **`ACTION_DOWN` determines the target:** If no view returns `true` for `ACTION_DOWN`, subsequent `MOVE`/`UP` events are not delivered to that subtree.
- **Interception:** A parent `ViewGroup` can intercept a gesture mid-stream inside `onInterceptTouchEvent()` (sending `ACTION_CANCEL` to the child).
- **Gesture conflicts** — A nested carousel can ask its parent to disallow interception on `ACTION_DOWN`. After touch slop, allow interception again for a perpendicular drag or when the child cannot scroll in that direction. Calling `requestDisallowInterceptTouchEvent(true)` after cancellation cannot reclaim the gesture.
- **Nested scrolling** lets children and parents share scroll deltas. `RecyclerView` implements `NestedScrollingChild3`, `CoordinatorLayout` implements `NestedScrollingParent3` and `NestedScrollView` implements both.

---

## 6. Multi-Screen Support, Themes & Memory Leaks

- **Units & Density:** Use **`dp`** for layout dimensions and **`sp`** for text (scales with user accessibility font settings, including non-linear font scaling in Android 14+). Provide vector drawables (`VectorDrawable`) instead of per-density PNGs wherever possible.
- **Resource qualifiers** — `layout-sw600dp` requires a smallest available width of at least 600 dp. Use `layout-w600dp` when current available width matters. Use `values-night` and theme attributes such as `?attr/colorSurface` for dark mode.
- **Image loading** — Picasso is deprecated. Consider Coil or Glide with lifecycle-aware cancellation and appropriately sized images.
- **View Memory Leaks:** Avoid storing `View` or `Activity` `Context` in static fields, singletons, or long-lived callbacks; cancel `ValueAnimator`s and unregister listeners in `onDetachedFromWindow()` or `onStop()`.

---

## 7. View–Compose Interoperability & Incremental Migration

### Embedding Compose in XML / Views (`ComposeView`)
In a Fragment view, tie the composition to the view tree’s lifecycle. For a `ComposeView` in a pooling container such as a current RecyclerView, the default `DisposeOnDetachedFromWindowOrReleasedFromPool` strategy supports reuse across temporary detachments.
```kotlin
// Fragment.onViewCreated excerpt. Assume composeView is a ComposeView
// and ProfileHeader is an app-defined no-argument composable.
composeView.apply {
    setViewCompositionStrategy(
        androidx.compose.ui.platform.ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed
    )
    setContent { androidx.compose.material3.MaterialTheme { ProfileHeader() } }
}
```

### Embedding Views in Compose (`AndroidView`)
- Create each View in `factory` and bind its current state in `update`. With Compose UI 1.4+, a non-null `onReset` opts into reuse in compatible containers such as lazy lists. Reset transient state there. Use `onRelease` for final cleanup when Compose permanently releases the instance.
- This small example clears the previous label on reset and binds the current label on each update. A Maps SDK `MapView` also requires forwarding host lifecycle events, including creation, start, resume, pause, stop and destruction. Calling only `onDestroy()` on release is insufficient.
```kotlin
import android.widget.TextView
import androidx.compose.runtime.Composable
import androidx.compose.ui.viewinterop.AndroidView

@Composable
fun LegacyLabel(label: String) {
    AndroidView(
        factory = { context -> TextView(context) },
        onReset = { view -> view.text = "" },
        update = { view -> view.text = label }
    )
}
```

### When Should Existing View-Based Apps Adopt Compose Incrementally?
- **Adopt incrementally (do not do big-bang rewrites):**
  1. **New screens & features first:** Build new flows in Compose inside existing Fragments (`ComposeView`) or Single-Activity Compose Navigation.
  2. **Shared Design System tokens:** Expose Compose `MaterialTheme` tokens backed by shared color, typography, and shape definitions so Compose and XML screens stay cohesive (prefer pure Compose tokens over deprecated XML theme adapters like `Mdc3Theme`).
  3. **Complex list cards / forms:** Replace multi-viewType XML adapters where dynamic state is painful.
  4. **Keep stable, specialized Views for last (or wrap with `AndroidView`):** Mature custom canvas charts, `WebView`, `MapView`, or `PlayerView` (`Media3`) can remain View-based via `AndroidView` until a native Compose equivalent justifies the rewrite cost.
