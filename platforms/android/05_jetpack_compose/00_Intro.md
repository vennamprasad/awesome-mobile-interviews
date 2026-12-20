# 🎨 Jetpack Compose Architecture & Engineering Mastery

> **The modern declarative UI toolkit for Android — from state modeling, 3-phase rendering, and Strong Skipping to side effects, type-safe navigation, adaptive layouts, and Material 3 design systems.**

---

## 🏗️ The Declarative Paradigm Shift

Jetpack Compose replaces the imperative Android View mutation model with a reactive, Kotlin-native declarative model (`UI = f(state)`):

```text
Imperative Views (Legacy)           Declarative Compose (Modern)
+-----------------------+           +-----------------------+
| Mutate View Directly  |           | State Flows Down      |
| findViewById()        |    ───>   | Events Flow Up        |
| view.isGone = true    |           | UI = f(State)         |
+-----------------------+           +-----------------------+
```

```mermaid
graph LR
    State["App State (StateFlow / State)"] -->|"Inputs"| Composable["Composable Functions"]
    Composable -->|"Composition -> Layout -> Draw"| UI["Rendered Screen"]
    UI -->|"User Interaction"| Events["Event Callbacks"]
    Events -->|"Updates"| State
```

---

## 📑 Core Chapters in this Module

| Chapter | Topic | Highlights |
| :--- | :--- | :--- |
| **[02. Compose Overview](./02_Overview.md)** | Core Mental Model | Declarative UI, Composition vs Recomposition, Slot Table, and View-system comparison. |
| **[03. Core Q&A](./03_Interview_Questions_QA.md)** | Fundamentals | `@Composable` rules, `remember` vs `rememberSaveable`, `Saver`, recomposition. |
| **[04. State Management](./04_State_Management.md)** | Reactive State | State hoisting, stateless composables, `derivedStateOf`, `snapshotFlow`. |
| **[05. Side-Effects Mastery](./05_Side_Effects.md)** | Lifecycle Effect APIs | `LaunchedEffect`, `rememberCoroutineScope`, `rememberUpdatedState`, `DisposableEffect`, `produceState`. |
| **[06. Layout & UI](./06_Layout__UI.md)** | Layout Hierarchy | Modifier order, `Row`/`Column`/`Box`, `LazyColumn` keys, `FlowRow`, `HorizontalPager`, custom `Layout`. |
| **[07. Navigation](./07_Navigation.md)** & **[18. Advanced Navigation](./18_Advanced_Navigation.md)** | Type-Safe Navigation | Navigation 2.8+ `@Serializable` routes, `toRoute()`, nested graphs, deep links, multi-backstack. |
| **[08. ViewModel Integration](./08_ViewModel_Integration.md)** | Lifecycle State | `collectAsStateWithLifecycle()`, `SharingStarted.WhileSubscribed(5_000)`, `SavedStateHandle`. |
| **[09. Material 3 Theming](./09_Theming__Material_Design.md)** | Design Systems | Dynamic Color, `MaterialTheme` tokens, `enableEdgeToEdge()`, `CompositionLocal`. |
| **[10. Animations](./10_Animations.md)** | Motion & Physics | `animate*AsState`, `animateContentSize`, `AnimatedVisibility`, `AnimatedContent`, `SharedTransitionLayout`. |
| **[11. Performance Optimization](./11_Performance__Optimization.md)** & **[19. Deep Dive](./19_Performance_Deep_Dive.md)** | Internals & Tuning | Strong skipping by default from Kotlin 2.0.20, `@Stable`/`@Immutable`, Compose phases, slot table, snapshot isolation. |
| **[12. UI Testing](./12_Testing.md)** | Compose Testing | `createComposeRule()`, `StateRestorationTester`, `mainClock`, semantics, screenshot testing. |
| **[13. Interoperability](./13_Interoperability.md)** | Hybrid Migration | `AndroidView` (`onReset`/`onRelease`), `ComposeView`, `ViewCompositionStrategy`. |
| **[17. Advanced UI & Adaptive](./17_Advanced_UI__Layouts.md)** | Advanced UI | `SubcomposeLayout`, `Modifier.Node`, M3 `SwipeToDismissBox`, `WindowSizeClass` & adaptive scaffolds. |
| **[23. Architecture & Best Practices](./23_Architecture__Best_Practices.md)** | Production Patterns | UDF, modularization, accessibility (`semantics`, 48dp touch targets), previews. |
