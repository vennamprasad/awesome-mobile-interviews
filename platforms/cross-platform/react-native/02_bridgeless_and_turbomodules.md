# React Native New Architecture: Bridgeless Mode and TurboModules

> **Understand the runtime boundary behind JSI, Fabric, Codegen, and TurboModules without assuming the new architecture makes every native call synchronous or free.**

React Native's New Architecture replaces several legacy constraints and enables modern React concurrency and tighter native integration. JSI is the JavaScript/native interface; Fabric is the renderer; TurboModules are the native module system; Codegen generates typed bindings from a declared interface. Bridgeless mode removes dependence on the legacy bridge in the supported runtime configuration. These pieces work together, but each has distinct responsibilities.

See the [React Native New Architecture documentation](https://reactnative.dev/architecture/landing-page) and [Turbo Native Modules guide](https://reactnative.dev/docs/turbo-native-modules-introduction).

## 1. The Components and Their Boundaries

- **JSI:** A C++ interface through which a JavaScript engine can interact with native host objects and functions. It avoids the legacy bridge's JSON-serialized message queue for these interactions; it does not make all work cheap or safe.
- **Fabric:** The renderer and shadow-tree architecture that supports synchronous layout access in appropriate phases and React's concurrent rendering model.
- **TurboModules:** A module system with lazy access and generated bindings for typed native module specs. A module can still perform asynchronous work; choose sync APIs only for small, bounded operations where blocking is safe.
- **Codegen:** Generates native scaffolding from a typed JS/TS specification. Generated interfaces improve contract consistency but do not validate business rules, permissions, or runtime data automatically.
- **Bridgeless mode:** Runs without initializing the legacy bridge when the app and dependencies support the New Architecture. A library using legacy assumptions can still complicate migration.

Not every TurboModule requires a hand-written C++ implementation. Platform-specific module implementations can be written in Kotlin/Java and Swift/Objective-C, with C++ used where shared native code or lower-level integration is appropriate.

## 2. Design a Native Module Contract

Keep the JS/native contract narrow and versionable. Prefer typed inputs/results, explicit error categories, and asynchronous APIs for network, disk, permission, and other potentially blocking work. Do not expose a native object graph or long-running synchronous method to JavaScript.

For a module that accesses protected resources:

1. Request platform permission through the appropriate user-facing flow.
2. Check authorization again in native code at the point of use.
3. Validate every runtime argument even if Codegen generated the binding.
4. Make callbacks/promises cancellable where practical and release resources on teardown.
5. Return the least sensitive data required by the JS feature.

Use JSI as an interoperability mechanism, not as a security boundary or a promise of zero-copy performance.

## 3. Migration and Ecosystem Readiness

Inventory native modules and their New Architecture support before enabling a migration. Check transitive dependencies too. Test startup, navigation, deep links, push notifications, background execution, accessibility, and release builds; a successful development build is not sufficient evidence for a production rollout.

Use a staged migration when the project supports it. Pin framework and library versions, record which modules need replacement or upgrades, and create rollback criteria. Distinguish an app issue from a native-module incompatibility by testing a minimal reproduction and collecting native and JS traces.

## 4. Performance: Measure the Work, Not the Label

The New Architecture can remove specific serialization and scheduling bottlenecks, but it does not guarantee a frame rate. JS still has finite execution time; native rendering, layout, image processing, and GPU work still have budgets. Measure release builds on representative devices:

- JS and UI thread utilization during interactions.
- Frame drops during scrolling, transitions, and high-frequency events.
- Startup and module initialization cost.
- Memory retained by host objects, listeners, and native resources.
- Cost of payload conversion and repeated JS/native crossings.

Batch high-frequency updates, keep event payloads bounded, and move sustained CPU/GPU work into platform-appropriate code or workers. Avoid synchronous cross-boundary calls in hot paths.

## Interview Scenario

**A TurboModule removes a bridge bottleneck but scrolling still drops frames. What next?**

Inspect release traces for JS work, Fabric commits/layout, native main-thread work, image decode, and GPU time. Confirm the bottleneck before changing architecture; reduce event volume or rendering work where evidence points, and validate on slower devices.

## Further Reading

- [React Native: About the New Architecture](https://reactnative.dev/architecture/landing-page)
- [Turbo Native Modules](https://reactnative.dev/docs/turbo-native-modules-introduction)
- [Fabric Native Components](https://reactnative.dev/docs/fabric-native-components-introduction)

---

[⬅️ Back to React Native Engineering](./README.md) · [📚 Back to the Handbook](../../../README.md)
