# Compose Multiplatform on iOS: Rendering, Interop, and Trade-offs

> **A practical architecture guide for deciding what to share, understanding Compose UI rendering on iOS, and keeping native integration measurable.**

Kotlin Multiplatform (KMP) lets teams share Kotlin code across targets. Compose Multiplatform (CMP) is an optional UI framework that lets teams share Compose UI too. They are related but separate decisions: a team can share domain/data logic and keep SwiftUI on iOS, or share some or all screens with CMP.

For general KMP language, concurrency, and project structure, see the [KMP interview guide](./01_kmp_guide.md).

## 1. Choose a Sharing Boundary

Choose the boundary by product capability, not a code-sharing percentage:

| Approach | Shared | Platform-specific | Often a fit when |
|---|---|---|---|
| Shared domain/data | Business rules, networking, persistence contracts | SwiftUI/UIKit and Compose UI | Native UX and platform conventions are priorities |
| Shared design system/screens | Selected UI components and flows | System-specific navigation, permissions, and integrations | Product has repeatable cross-platform flows and Kotlin UI expertise |
| Mostly shared UI | Most presentation and feature logic | Platform adapters and a small set of native surfaces | Consistent product behavior outweighs native UI implementation |

Keep platform-specific responsibilities explicit: permissions, lifecycle integration, secure storage, background execution, push notifications, and system presentation often need native ownership even when the main screen is shared.

## 2. How Compose Multiplatform UI Renders on iOS

CMP runs Compose UI through its own rendering stack on iOS rather than translating each composable into a native `UIView` or SwiftUI control. The iOS integration uses Kotlin/Native and Skia through the Skiko rendering layer. That enables a common UI implementation, but it does not automatically reproduce every native platform convention or guarantee identical behavior to SwiftUI.

UIKit and SwiftUI interop provide escape hatches for platform-owned controls and screens. Treat interop as an intentional boundary: define who owns layout, accessibility semantics, focus, lifecycle, and state updates. Excessive nested interop can make gesture routing, sizing, and debugging harder.

## 3. iOS Integration and API Design

Expose a small, stable Kotlin API to Swift. Avoid leaking large Kotlin-specific type graphs through generated Objective-C interfaces. Prefer explicit platform-facing facades and stable DTOs; translate sealed hierarchies, generic types, and error models into Swift-friendly forms at the boundary.

For asynchronous APIs, design cancellation and lifecycle behavior deliberately. A Swift screen leaving the navigation stack should not keep collecting a shared flow or retain resources indefinitely. Choose an interop approach that is supported by the project and tested against its Kotlin, Xcode, and library versions.

Keep platform adapters in iOS source sets or native Swift code rather than scattering platform checks through shared business rules. Share policy and state transitions where useful; use dependency injection or expect/actual declarations for genuine platform variation.

## 4. Performance and User Experience

Do not assume shared UI is automatically faster or slower than SwiftUI. Benchmark representative flows in release builds on physical iPhones and iPads:

- Startup and first-screen readiness.
- Scrolling and animation frame pacing.
- Memory and image-heavy screen behavior.
- Text input, keyboard, accessibility, and focus interactions.
- Navigation transitions and mixed native/shared surfaces.
- Binary size and build iteration time.

Use native typography, system spacing, dynamic type, localization, and platform navigation expectations as product requirements. Validate VoiceOver semantics and focus order on the iOS build; code reuse does not establish accessibility parity.

## 5. Build, Distribution, and Team Ownership

Kotlin/Native compilation and Xcode integration create a cross-toolchain release path. Make Xcode and Kotlin plugin versions, framework linkage, signing, symbols, and CI build responsibilities explicit. Preserve the debug symbols needed to symbolicate native and Kotlin/Native frames.

Before adopting CMP, agree who owns Swift-specific incidents and API migrations, how native dependencies enter the shared module, and which framework boundary is supported by CI. A small pilot that includes a realistic native integration is more informative than a demo screen.

## Interview Scenario

**A team wants one UI codebase but depends on native payment sheets, platform-specific navigation, and accessibility behavior. What would you share?**

Start by identifying which user journeys and design-system components truly need identical behavior. Keep payment authorization and platform presentation native, define a narrow shared state/API boundary, prototype a representative screen with accessibility and navigation, then compare maintenance, UX quality, performance, and release complexity against native UI plus shared domain logic.

## Further Reading

- [Compose Multiplatform documentation](https://kotlinlang.org/docs/multiplatform/compose-multiplatform.html)
- [Kotlin Multiplatform documentation](https://kotlinlang.org/docs/multiplatform.html)
- [Kotlin Multiplatform on iOS](https://www.jetbrains.com/help/kotlin-multiplatform-dev/multiplatform-ios-integration-overview.html)

---

[⬅️ Back to Cross-Platform Engineering](../README.md) · [📚 Back to the Handbook](../../../README.md)
