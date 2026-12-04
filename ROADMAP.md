# 🗺️ Awesome Mobile Interviews Roadmap

This document outlines the planned content and modules across the Awesome Mobile Interviews & Engineering Handbook for Senior, Staff, and Lead Mobile Engineers.

## 🟢 Phase 1: Platform Mastery (Completed)
- [x] Android Core (19 Chapters: Components, Kotlin, Compose, System Design, Perfetto)
- [x] iOS Core (12 Chapters: Swift 6, SwiftUI, System Design, Persistence, Testing)
- [x] Distributed Mobile System Design (15 Chapters)
- [x] The Interview Vault

<!-- company-bank-counts:start -->
**210 company-bank entries**: 161 product-based and 49 service-based. Each direct company-guide folder counts once; a guide listed in both categories would count as two entries.
<!-- company-bank-counts:end -->

## 🟢 Phase 2: Advanced Architecture & Infrastructure (Completed)
- [x] **Observability & Reliability**: Datadog RUM, Sentry, Embrace.io, Firebase Crashlytics & Perf.
- [x] **Feature Management & Experimentation**: LaunchDarkly (SSE streaming), Statsig (Pulse metrics), Split.io, Eppo.
- [x] **Build Systems & Compilation**: Bazel, Buck2, Develocity, and Tuist.
- [x] **UI Automation & Device Testing**: [Mobile QA Strategy & Test Pyramid](./engineering/testing/01_mobile_qa_strategy_and_test_pyramid.md), [Jetpack Compose Testing & Roborazzi](./engineering/testing/02_jetpack_compose_ui_testing.md), [iOS XCUITest & Swift Testing](./engineering/testing/03_xcuitest_ios_automation.md), [Maestro Declarative YAML](./engineering/testing/04_maestro_declarative_automation.md), and Cloud Device Farms.
- [x] **Memory & Heap Forensics**: LeakCanary Shark analysis and Xcode Instruments.
- [x] **Headless Snapshot Testing**: Paparazzi, Roborazzi, and Point-Free.
- [x] **Binary Optimization & App Size**: Emerge Tools, DEX/Mach-O breakdown, and Reaper dead code elimination.
- [x] **Growth & Linking**: Branch.io Deferred Deep Linking and AppsFlyer MMP attribution.
- [x] **Release Orchestration**: Runway mobile release trains and automated health gating.
- [x] **Developer Experience (DevEx)**
  - [x] Gradle/Xcode build speed optimization.
  - [x] Setting up Remote Build Caching.
  - [x] Writing custom Static Analysis (Lint/SwiftLint) for teams.
- [x] **Data & Sync**
  - [x] Offline-first architecture patterns.
  - [x] Real-time sync using WebSockets/gRPC.
  - [x] Handling complex data migrations.

## 🟢 Phase 3: Growth, Business & Modern Tech (Completed)
- [x] **App Growth Engineering**
  - [x] [Server-Driven UI (SDUI) Frameworks](./engineering/growth-and-internals/01_Server_Driven_UI_SDUI.md)
  - [x] [Dynamic Feature Delivery & App Thinning](./engineering/growth-and-internals/02_Dynamic_Feature_Delivery_and_App_Thinning.md)
  - [x] [In-App Purchase (IAP) & Subscription State Machines](./engineering/growth-and-internals/03_In_App_Purchases_and_Subscriptions.md)
- [x] **Platform Internals**
  - [x] [Deep dive: Android Binder IPC & ART Runtime](./engineering/growth-and-internals/04_Android_Binder_IPC_and_ART_Internals.md)
  - [x] [Deep dive: iOS Objective-C Runtime, Mach & XPC](./engineering/growth-and-internals/05_iOS_Objective_C_Runtime_and_Mach_Internals.md)
- [x] **On-Device AI & Perception Computing**
  - [x] [Integrating Local LLMs & SLMs](./engineering/growth-and-internals/06_Local_LLMs_On_Device.md)
  - [x] [Real-time Image/Audio processing with MediaPipe](./engineering/growth-and-internals/07_Real_Time_Image_Audio_Processing_MediaPipe.md)
  - [x] [Agentic Mobile Systems: On-Device Tool-Use & AppIntents](./engineering/growth-and-internals/08_Agentic_Mobile_Systems_and_On_Device_Tool_Use.md)

## 🔮 Phase 4: Emerging Frontiers (In Progress & Planned)
- [x] **Production AI Quality & Operations**: Evaluation datasets, RAG and generation metrics, privacy-aware monitoring, and staged rollouts.
- [x] **AI Engineering for Mobile Developers**: The [12-topic AI curriculum](./engineering/ai/README.md) covers foundations, cloud integration, structured output, RAG, privacy, on-device AI, agents/tools, evaluation/operations, system design, testing, multimodal features, and AI UX.
- [x] **Cross-Platform Deep Dives**: [Compose Multiplatform on iOS](./platforms/cross-platform/kmp/02_compose_multiplatform_on_ios.md), [Flutter rendering and Impeller](./platforms/cross-platform/flutter/02_impeller_performance.md), and [React Native's New Architecture](./platforms/cross-platform/react-native/02_bridgeless_and_turbomodules.md), with measurement, platform trade-offs, and migration concerns.
- [x] **Spatial & Ambient Computing**: [visionOS spatial design](./engineering/emerging-tech/02_VisionOS_and_Spatial.md) and [Android XR & Wear OS](./engineering/emerging-tech/07_Android_XR_and_Wear_OS.md), including Android XR, watch apps, Tiles, and ambient surfaces.
- [x] **Hands-On Interview Practice**: Added a reusable [practice hub](./interviews/practice/README.md) and a scored [offline-first paginated feed exercise](./interviews/practice/01_Offline_First_Paginated_Feed.md) with deterministic concurrency and failure scenarios.

## 🤝 How to Help
If you are an expert in any of these areas, we would love your contribution!
1. Pick a topic from the roadmap.
2. Create an Issue to discuss the outline.
3. Submit a PR with the content.

---
*Last Updated: 2026-12-03*
