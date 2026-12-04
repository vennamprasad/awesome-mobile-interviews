# Technical Accuracy Review

**Audit date:** 2026-12-04

## Review Scope

This report identifies version-sensitive and high-impact claims that require official-document verification before a guide is labeled `verified`.

It does not claim that every code example has been compiled against a real platform SDK. The repository snippet harness performs Markdown fence inventory and platform syntax checks when runtimes are available.

## Android

| Area | Claim to verify | Recommended source |
| :--- | :--- | :--- |
| Jetpack Compose | Latest stable APIs, adaptive APIs, and lifecycle behavior | Android Developers and AndroidX release notes |
| Kotlin | Language and coroutines version behavior | Kotlin releases and official coroutine documentation |
| Gradle/AGP | Build configuration and configuration-cache support | Android Studio/AGP and Gradle release notes |
| Lifecycle | Activity, Fragment, SavedState, process-death behavior | Android developers lifecycle and process documentation |
| Media3 | Player, DRM, background playback, and API compatibility | AndroidX Media3 documentation |
| WorkManager | Constraint, background, and foreground-service boundaries | AndroidX WorkManager documentation |
| Security | R8, Keystore, FLAG_SECURE, root-integrity, and anti-tampering claims | Android security and OWASP MASTG guidance |

## iOS

| Area | Claim to verify | Recommended source |
| :--- | :--- | :--- |
| Swift 6 | Strict concurrency, actor isolation, and Sendable behavior | Swift Evolution and Apple Swift documentation |
| SwiftUI | iOS-version availability, observation APIs, navigation, and lifecycle | Apple SwiftUI documentation |
| UIKit | Scene lifecycle and UIViewController transitions | Apple UIKit documentation |
| SwiftData | iOS availability and migration behavior | Apple SwiftData documentation |
| Combine | Operator and scheduling behavior | Apple Combine documentation |
| Xcode/StoreKit | Signing, build, TestFlight, and StoreKit APIs | Apple developer documentation |
| Security | ARC, Keychain, ATS, Entitlements, Secure Enclave | Apple security and platform documentation |

## Cross-Platform

| Area | Claim to verify | Recommended source |
| :--- | :--- | :--- |
| Flutter/Impeller | Available backends and device/OS support | Flutter and Impeller documentation |
| React Native | New Architecture, Fabric, JSI, TurboModules, and Hermes support | React Native documentation |
| Kotlin Multiplatform | Shared UI/logic support and iOS tooling status | Kotlin Multiplatform and Compose Multiplatform documentation |
| Dart | SDK and null-safety/runtime behavior | Dart documentation |

## System Design and Engineering

Verify mobile-specific assumptions around:

- Offline synchronization and conflict resolution.
- Pagination and cursor reuse.
- Push notification delivery.
- App-store staged rollout and rollback.
- Observability sampling and privacy.
- AI API availability and model behavior.
- Third-party SDK licensing and maintenance.

## Claim Handling Policy

Before upgrading a guide to `status: verified`:

1. Confirm the current API or platform behavior with an official source.
2. Record the source URL and review date.
3. Test code or clearly label it illustrative.
4. Separate stable framework concepts from version-specific APIs.
5. Add a migration note for deprecated behavior.
6. Re-run the snippet and link validators.

## Priority Files

1. `platforms/android/`
2. `platforms/ios/`
3. `platforms/cross-platform/`
4. `engineering/security/`
5. `engineering/growth-and-internals/`
6. `engineering/ai/`
