# 🧭 Career Path Selection Guide (Role & Skill Tracks)

> **Choose the right mobile engineering career track using a practical role-based and skill-based matrix — inspired by [roadmap.sh](https://roadmap.sh/) and mapped directly to this handbook.**

![Career Path](https://img.shields.io/badge/Track-Career_Path_Selection-blue?style=for-the-badge)

*(Note: Personal progress tracking dashboards such as [roadmap.sh/dashboard](https://roadmap.sh/dashboard) require signing in; this guide links directly to the public role-based roadmaps.)*

---

## 1. Quick Track Selector

```mermaid
flowchart TD
    Start["What energizes you most?"] --> UI["Building native UI and platform experiences"]
    Start --> XP["Shipping iOS + Android from one codebase"]
    Start --> Sys["Architecture, reliability, and scale"]
    Start --> Quality["Tooling, security, or automated quality"]
    Start --> AI["On-device ML, agents, and Python backends"]
    Start --> People["Coaching engineers and leading teams"]

    UI --> Native["Android / iOS Developer"]
    XP --> Cross["Flutter / React Native / KMP"]
    Sys --> Arch["Staff+ IC / Mobile Architect"]
    Quality --> Spec["Platform DevEx / QA SDET / AppSec"]
    AI --> MobileAI["Mobile AI / Edge ML Engineer"]
    People --> EM["Engineering Manager"]
```

---

## 2. Role-Based Career Path Matrix

Pick **one primary role track** below for the next 6–12 months. Switching later is straightforward once core fundamentals are strong (see [Career Development & Transitions](./05_Career_Development_and_Transitions.md)).

| Role Track | Best Fit If You Enjoy | Core Focus | Best Company Context | Handbook Track | External Roadmap |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Android Developer** | Kotlin, UI systems, OS lifecycle, deep Android internals | Compose, Coroutines/Flow, Room, Hilt, Gradle, Performance | Product companies with large Android user bases, OEMs, FinTech | [Android Mastery](../../platforms/android/README.md) | [roadmap.sh/android](https://roadmap.sh/android) |
| **iOS Developer** | Swift, polished native interactions, Apple ecosystem | SwiftUI/UIKit, Swift Concurrency, ARC, SwiftData, SPM, Instruments | Consumer apps, design-driven teams, Apple-first products | [iOS Mastery](../../platforms/ios/README.md) | [roadmap.sh/ios](https://roadmap.sh/ios) |
| **Flutter Developer** | Fast UI iteration, custom rendering, single Dart codebase | Dart, Widget lifecycle, BLoC/Riverpod, Impeller, platform channels | Startups, agencies, multi-platform consumer & enterprise apps | [Cross-Platform](../../platforms/cross-platform/README.md) | [roadmap.sh/flutter](https://roadmap.sh/flutter) |
| **React Native Developer** | TypeScript/React ecosystem, shared web + mobile teams | JSI/Fabric/TurboModules, Hermes, Expo, native bridges | Web-heavy product companies, fast-moving startups, brownfield apps | [Cross-Platform](../../platforms/cross-platform/README.md) | [roadmap.sh/react-native](https://roadmap.sh/react-native) |
| **Kotlin Multiplatform (KMP)** | Sharing business logic while keeping native UI (or CMP) | Shared source sets, `expect`/`actual`, coroutines interop, Compose Multiplatform | Android-strong teams expanding to iOS without duplicating domain logic | [Cross-Platform](../../platforms/cross-platform/README.md) | — |
| **Mobile Platform / DevEx / CI-CD** | Developer productivity, fast builds, safe releases | Build systems (Gradle/Bazel/Tuist), Fastlane, CI/CD, observability, release trains | Scale-ups and large mobile orgs (20+ engineers) | [Tools & DevOps](../../engineering/tools-and-devops/README.md) | [roadmap.sh/devops](https://roadmap.sh/devops) |
| **Mobile QA / SDET** | Reliability, automation harnesses, catching regressions early | Test pyramid, Compose UI tests, XCUITest, Maestro, device farms | Regulated apps, high-frequency release teams, e-commerce | [Testing & QA](../../engineering/testing/README.md) | [roadmap.sh/qa](https://roadmap.sh/qa) |
| **Mobile Security / AppSec** | Threat modeling, cryptography, reverse engineering defense | OWASP MASVS/MASTG, Keystore/Keychain, pinning, RASP, auth flows | Banking, FinTech, healthcare, payments, identity apps | [Mobile Security](../../engineering/security/README.md) | [roadmap.sh/cyber-security](https://roadmap.sh/cyber-security) |
| **Mobile AI / Edge ML** | On-device models, tool-calling agents, FastAPI backends | Quantization, CoreML/LiteRT, local LLMs, RAG, evals, Python APIs | AI-first products, camera/audio/assistant apps, edge computing | [AI Engineering](../../engineering/ai/README.md) • [Python Track](../../engineering/python/README.md) | [roadmap.sh/ai-engineer](https://roadmap.sh/ai-engineer) |
| **Staff+ / Mobile Architect (IC)** | High-ambiguity systems, cross-team technical strategy | Offline-first sync, SDUI, modularization, RFCs/ADRs, trade-offs | Senior+ IC roles in mid-to-large engineering organizations | [System Design](../../engineering/system-design/README.md) • [Tech Leadership](../leadership/02_Technical_Leadership.md) | [roadmap.sh/software-architect](https://roadmap.sh/software-architect) |
| **Engineering Manager (EM)** | Growing people, delivery health, cross-functional alignment | 1:1s, hiring, calibration, roadmap execution, org design | Teams of 5+ engineers once you have Senior+ execution credibility | [Engineering Management](../leadership/01_Engineering_Management.md) | [roadmap.sh/engineering-manager](https://roadmap.sh/engineering-manager) |

---

## 3. 15-Minute Self-Assessment Scorecard

Score each statement from **1** (drains energy) to **5** (gives energy). Your top 2 scores point to your strongest primary + secondary track.

| Dimension | Score (1–5) | Corresponding Track |
| :--- | :---: | :--- |
| Pixel-level native UI, animations, and platform conventions | `___` | Android / iOS |
| Delivering iOS and Android features simultaneously with a small team | `___` | Flutter / React Native / KMP |
| Cutting build times, stabilizing CI/CD, and smoothing release trains | `___` | Mobile Platform / DevEx |
| Designing automated test suites and eliminating flaky regressions | `___` | Mobile QA / SDET |
| Hardening auth, encryption, and runtime tamper resistance | `___` | Mobile Security / AppSec |
| Integrating LLMs, on-device inference, and Python APIs | `___` | Mobile AI / Edge ML |
| Writing RFCs, aligning architectures across teams, owning trade-offs | `___` | Staff+ IC / Mobile Architect |
| Mentoring, hiring, running 1:1s, and improving team delivery | `___` | Engineering Manager |

### Sanity-Check Questions
1. **Market demand:** Are there active roles for this track in your target location/remote market?
2. **Evidence gap:** What is the smallest project or work assignment that proves readiness in the next 6 weeks?
3. **Reversibility:** How easily can you pivot back or combine this track with your current platform?

---

## 4. Skill-Based Add-Ons (T-Shaped Pairing)

Once you pick a primary role, pair it with **one or two cross-cutting skills** (similar to skill-based roadmaps on `roadmap.sh`):

| Primary Role | High-Leverage Skill Pairings | Handbook Links |
| :--- | :--- | :--- |
| **Android / iOS** | Mobile System Design + Observability + Testing | [System Design](../../engineering/system-design/README.md) • [Observability](../../engineering/tools-and-devops/observability/README.md) • [Testing](../../engineering/testing/README.md) |
| **Flutter / React Native / KMP** | Native Internals + Backend APIs + CI/CD | [Growth & Internals](../../engineering/growth-and-internals/README.md) • [Backend & Cloud](../../engineering/backend-and-cloud/README.md) • [CI/CD](../../engineering/tools-and-devops/ci-cd/README.md) |
| **Senior → Staff+ IC** | System Design + Technical Leadership + Security | [System Design](../../engineering/system-design/README.md) • [Technical Leadership](../leadership/02_Technical_Leadership.md) • [Security](../../engineering/security/README.md) |
| **Any Role Adding AI** | Python + On-Device ML / RAG / Evaluation | [AI Engineering](../../engineering/ai/README.md) • [Python Track](../../engineering/python/README.md) |

---

## 5. Dual-Track Career Progression

```mermaid
flowchart LR
    L1["Junior / L1<br/>Core language & UI"] --> L2["Mid / L2<br/>Features, tests & debugging"]
    L2 --> L3["Senior / L3<br/>End-to-end ownership & architecture"]
    L3 --> IC["Staff+ / Principal (IC)<br/>Org-wide technical leverage"]
    L3 --> EM["Engineering Manager<br/>People, hiring & team delivery"]
    IC --> Arch["Mobile Architect / Distinguished"]
    EM --> Dir["Director / Head of Mobile"]
```

- **Stay on the IC track** if you get the most satisfaction from deep technical ambiguity, design reviews, code leverage, and architecture.
- **Explore the EM track** if you enjoy coaching people, clarifying priorities, hiring, and resolving team friction — test it with mentoring or project leadership first before committing.

---

## 6. Next Steps

1. Pick **1 primary role** and **1 skill add-on** from Sections 2 and 4.
2. Follow the corresponding [Interview Vault guide](../../Interviews/README.md) and [Career Development & Transitions](./05_Career_Development_and_Transitions.md) plan (6-week, 6-month, 2–3 year horizons).
3. Update your resume and portfolio around your chosen track using the [Resume Guide](./01_Resume_Guide.md) and [Job Search & Portfolio Guide](./04_Job_Search_and_Portfolio.md).
