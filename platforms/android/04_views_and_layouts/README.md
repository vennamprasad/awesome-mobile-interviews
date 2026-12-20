# 🖼️ Android Classic View System & UI Engineering

> **Comprehensive guide to the Android View system: View vs ViewGroup, ConstraintLayout, Measure/Layout/Draw passes, RecyclerView internals, Touch Event Dispatch, and View–Compose Interoperability.**

![AndroidUI](https://img.shields.io/badge/UI-View_System-3DDC84?style=for-the-badge&logo=android)
![Layouts](https://img.shields.io/badge/Layout-ConstraintLayout-blue?style=for-the-badge)
![Rendering](https://img.shields.io/badge/Rendering-Measure_Layout_Draw-orange?style=for-the-badge)

---

## 📖 Chapter Index

- **[Android Views, Layouts & Rendering Deep Dive](./01_views_and_layouts.md)**
  - **1. Core View Hierarchy & Binding:** `View` vs `ViewGroup`, `LayoutInflater`, View Binding, Data Binding and Fragment leak prevention.
  - **2. Layouts, Densities & Overdraw:** `ConstraintLayout` (chains, barriers, guidelines), `LinearLayout` weight double-measurement, `ViewStub`/`<merge>`, overdraw debugging, and `dp`/`sp`/qualifiers.
  - **3. Measure, Layout & Draw Pipeline:** `MeasureSpec` (`EXACTLY`, `AT_MOST`, `UNSPECIFIED`), `requestLayout()` vs `invalidate()`, custom view measurement & state saving (`BaseSavedState`).
  - **4. RecyclerView Recycling Internals:** Scrap, hidden children, cached holders, `ViewCacheExtension`, `RecycledViewPool`, `DiffUtil`, `ListAdapter`, `AsyncListDiffer` and stable IDs.
  - **5. Touch Event Dispatch & Nested Scrolling:** `dispatchTouchEvent()`, `onInterceptTouchEvent()`, `onTouchEvent()`, `requestDisallowInterceptTouchEvent()`, gesture conflicts, and `NestedScrollingParent3`.
  - **6. Multi-Screen Support, Themes & Memory Leaks:** Density, window size qualifiers, dark mode, image loading and listener cleanup.
  - **7. View–Compose Interoperability:** `ComposeView`, `ViewCompositionStrategy`, `AndroidView` reuse and incremental adoption.

---

> [!NOTE]
> For modern declarative UI development with Jetpack Compose, see our dedicated **[Jetpack Compose Guide](../05_jetpack_compose/README.md)**.
