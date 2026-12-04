# Content Audit

## Scope

This report identifies verified, high-confidence, and potential content issues. It does not claim that every code example or API statement was executed. Time-sensitive claims require official-documentation verification.

## Verified Structural Issues

### Company-bank duplication

The audit identified 184 company guides normalized from the same preparation template. The remaining guides include richer content for Google and Deloitte and possibly more differentiated material. Generic company pages should not imply verified company-specific processes.

Evidence:

- `interviews/product-based/README.md`
- `interviews/service-based/README.md`
- `interviews/product-based/Amazon/Amazon.md`
- `interviews/service-based/Accenture/Accenture.md`
- `interviews/product-based/Google/Google.md`
- `interviews/service-based/Deloitte/Deloitte.md`

### Contributor safeguards

The repository now includes NDA and confidential-content guidance in:

- `.github/ISSUE_TEMPLATE/interview_experience.md`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `CONTRIBUTING.md`

This is a positive maintainability and open-source improvement.

### Mermaid coverage

The audit rendered 122 Mermaid blocks successfully in an external batch render. No Mermaid parse failure remained in the repository content inventory at audit time.

## Duplicate and Overlapping Content

| Area | Duplicated or overlapping subjects | Recommendation |
| :--- | :--- | :--- |
| Career/job search | Resume, portfolio, interview, and outreach advice | Define canonical guides and cross-link |
| Android and iOS | Architecture, lifecycle, concurrency, testing | Preserve platform-specific mechanics and add a shared comparison appendix |
| System design | Mobile feed/chat/ride/video examples | Add reusable requirements and client-state framework |
| Interview foundations | Interview framework and L1 guides | Keep framework for process and L1 guides for platform depth |
| Company banks | Generic preparation sections repeated 184 times | Add metadata and require verified company-specific evidence |
| Security | Banking guide nested under general security | Define whether it is an advanced track or part of core security |

## Missing Topics

High-value additions or explicit roadmap entries include:

- Guide metadata and editorial status.
- Platform-version compatibility matrices.
- Kotlin/Swift/Dart/TypeScript prerequisite chapters.
- Mobile accessibility as a first-class learning track.
- Privacy threat modeling and mobile data governance.
- App-store release recovery and staged-rollout practice.
- Mobile observability exercises with test traces.
- Mobile performance baselines and benchmark methodology.
- More cross-platform parity in system design and live coding.
- Contribution examples for adding a verified company interview round.

## Potentially Outdated or Version-Sensitive Areas

The following should be checked against official current documentation before a "verified" label is applied:

- Swift concurrency and strict concurrency APIs.
- Jetpack Compose and AndroidX/AGP versions.
- Flutter Impeller support and platform behavior.
- React Native New Architecture, Hermes, JSI, and Fabric APIs.
- Kotlin Multiplatform and Compose Multiplatform support.
- App Store and Google Play policies.
- Billing, in-app purchase, privacy, and SDK licensing APIs.
- AI SDK names and model availability.
- Third-party observability and feature-management product pricing or APIs.

No outdated claim is marked as verified solely by this audit.

## Technical Quality Problems

- Some examples use persuasive metrics that may appear too absolute.
- A few guides claim broad guarantees such as 60/120 FPS or 99.9% stability where the result depends on implementation and environment.
- The repository includes many conceptual descriptions but fewer fully runnable exercises.
- Company pages vary in evidence depth.
- Career and people-management content needs local employment and legal caveats.
- Coding challenges should identify language/runtime versions and test frameworks.

## Learning Path Gaps

The repository should add explicit stage gates:

1. Prerequisites
2. Entry-level curriculum
3. Mid-level ownership
4. Senior trade-offs
5. Staff/Principal cross-team scope
6. Engineering management and technical leadership

Android and iOS have strong platform curricula. Cross-platform and KMP need stronger read-before-start guidance and completion checks.

## Platform Coverage Assessment

| Platform | Strength | Main Gap |
| :--- | :--- | :--- |
| Android | Broad curriculum and interview depth | More runnable/integration tests and current Gradle examples |
| iOS | Swift, SwiftUI, UIKit, concurrency, and system design coverage | More versioned migration and testing depth |
| Flutter | Topic coverage in cross-platform section | A deeper numbered learning path |
| React Native | New Architecture content | A fuller lifecycle, native interop, and testing progression |
| KMP | Present in cross-platform platform docs | Missing a complete beginner-to-production learning sequence |

## Recommended Content Metadata

```yaml
audience: entry|mid|senior|staff
platform: android|ios|flutter|react-native|kmp|cross-platform
difficulty: beginner|intermediate|advanced
status: draft|reviewed|verified
source: official|first-hand|public-community|general
last_reviewed: YYYY-MM-DD
owner: maintainer-or-team
```
