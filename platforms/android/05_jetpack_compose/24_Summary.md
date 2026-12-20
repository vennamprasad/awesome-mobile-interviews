# Summary

**Key Concepts to Master:**

- **State & Snapshot System** — `remember`, `rememberSaveable`, `StateFlow` (`collectAsStateWithLifecycle`), `derivedStateOf`, `produceState`, `snapshotFlow`, MVCC Snapshot isolation.
- **3-Phase Pipeline & Performance** — Composition -> Layout -> Draw, phase-deferred reads (`offset { }`, `graphicsLayer { }`), Slot Table, Strong Skipping Mode (enabled by default since Kotlin 2.0.20), `@Stable`/`@Immutable`, Baseline Profiles.
- **Side Effects & Lifecycle** — `LaunchedEffect`, `DisposableEffect`, `rememberCoroutineScope`, `rememberUpdatedState`, `SideEffect`, `RememberObserver`, `LifecycleEventEffect`.
- **Layouts, Material 3 & Adaptive UI** — Modifier ordering, `Modifier.Node`, `LazyColumn` keys/`contentType`, `FlowRow`, `HorizontalPager`, `SubcomposeLayout`, `WindowSizeClass`, `enableEdgeToEdge()`.
- **Type-Safe Navigation 2.8+** — `@Serializable` routes, `toRoute()`, nested graphs, deep links, multi-backstack bottom bars.
- **Testing & Interoperability** — `createComposeRule()`, `StateRestorationTester`, `mainClock`, accessibility semantics, screenshot testing, `AndroidView` (`onReset`/`onRelease`), `ComposeView` (`ViewCompositionStrategy`).
- **Architecture & Best Practices** — UDF `ViewModel`, stateless UI composables, accessibility (`48.dp` touch targets, `mergeDescendants`), `PickVisualMedia`.

**Interview Tips:**

1. Explain when a placement read can skip composition, why a cached click handler may need both `item.id` and `onClick` as keys, and how lifecycle-aware collection affects the UI subscription. Whether upstream work stops depends on how the flow is shared.
2. Connect Compose state choices to Android lifecycle events (configuration changes vs OS process death).
3. Know migration and interop strategies for hybrid View + Compose codebases.
4. Highlight accessibility semantics and testing alongside UI code.

**Authoritative Resources:**

- [Jetpack Compose Documentation](https://developer.android.com/develop/ui/compose)
- [Compose Performance](https://developer.android.com/develop/ui/compose/performance) and [Strong Skipping](https://developer.android.com/develop/ui/compose/performance/stability/strongskipping)
- [Compose Side Effects](https://developer.android.com/develop/ui/compose/side-effects)
- [Type-Safe Navigation in Compose](https://developer.android.com/guide/navigation/design/type-safe-nav)
- [Compose Testing & Semantics](https://developer.android.com/develop/ui/compose/testing)
- [Jetpack Compose UI Testing Guide (Repo)](../../../engineering/testing/02_jetpack_compose_ui_testing.md)
