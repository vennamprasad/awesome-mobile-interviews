# Summary

**Key Concepts to Master:**

- **State & Snapshot System** — `remember`, `rememberSaveable`, `StateFlow` (`collectAsStateWithLifecycle`), `derivedStateOf`, `produceState`, `snapshotFlow`, MVCC Snapshot isolation.
- **3-Phase Pipeline & Performance** — Composition -> Layout -> Draw, phase-deferred reads (`offset { }`, `graphicsLayer { }`), Slot Table, Strong Skipping Mode (Kotlin 2.0.20+), `@Stable`/`@Immutable`, Baseline Profiles.
- **Side Effects & Lifecycle** — `LaunchedEffect`, `DisposableEffect`, `rememberCoroutineScope`, `rememberUpdatedState`, `SideEffect`, `RememberObserver`, `LifecycleEventEffect`.
- **Layouts, Material 3 & Adaptive UI** — Modifier ordering, `Modifier.Node`, `LazyColumn` keys/`contentType`, `FlowRow`, `HorizontalPager`, `SubcomposeLayout`, `WindowSizeClass`, `enableEdgeToEdge()`.
- **Type-Safe Navigation 2.8+** — `@Serializable` routes, `toRoute()`, nested graphs, deep links, multi-backstack bottom bars.
- **Testing & Interoperability** — `createComposeRule()`, `StateRestorationTester`, `mainClock`, accessibility semantics, screenshot testing, `AndroidView` (`onReset`/`onRelease`), `ComposeView` (`ViewCompositionStrategy`).
- **Architecture & Best Practices** — UDF `ViewModel`, stateless UI composables, accessibility (`48.dp` touch targets, `mergeDescendants`), `PickVisualMedia`.

**Interview Tips:**

1. Always explain *why* (e.g., why phase deferral skips Composition, why `remember(item.id)` prevents stale closures, why `collectAsStateWithLifecycle` saves battery).
2. Connect Compose state choices to Android lifecycle events (configuration changes vs OS process death).
3. Know migration and interop strategies for hybrid View + Compose codebases.
4. Highlight accessibility semantics and testing alongside UI code.

**Authoritative Resources:**

- [Jetpack Compose Documentation](https://developer.android.com/develop/ui/compose)
- [Compose Performance & Strong Skipping](https://developer.android.com/develop/ui/compose/performance)
- [Compose Side Effects](https://developer.android.com/develop/ui/compose/side-effects)
- [Type-Safe Navigation in Compose](https://developer.android.com/guide/navigation/design/type-safe-nav)
- [Compose Testing & Semantics](https://developer.android.com/develop/ui/compose/testing)
- [Jetpack Compose UI Testing Guide (Repo)](../../../engineering/testing/02_jetpack_compose_ui_testing.md)
