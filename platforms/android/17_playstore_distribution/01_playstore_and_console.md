# 🛒 Play Store, App Signing, Vitals & Release Engineering Guide
> **Targeted for Mid – Senior Android Developer / Release Engineer Roles**
> **Note:** Covers Android App Bundles (AAB), Play App Signing (upload vs app signing keys), Android Vitals thresholds, In-App Updates, Play Integrity, Play Billing, and Google Play Target API policies.

![Play Store](https://img.shields.io/badge/Google-Play_Store-414141?style=for-the-badge&logo=googleplay&logoColor=white)
![Console](https://img.shields.io/badge/Console-Dashboard-blue?style=for-the-badge)
![Release](https://img.shields.io/badge/Phase-Release-green?style=for-the-badge)

---

## 📖 Table of Contents
- [1. App Bundles (AAB) & Play App Signing](#1-app-bundles-aab--play-app-signing)
- [2. Release Tracks, Staged Rollouts & Rollbacks](#2-release-tracks-staged-rollouts--rollbacks)
- [3. Android Vitals & Bad Behavior Thresholds](#3-android-vitals--bad-behavior-thresholds)
- [4. In-App Updates, Play Integrity & Play Billing](#4-in-app-updates-play-integrity--play-billing)
- [5. Target SDK Policy, Pre-Launch Reports & Compliance](#5-target-sdk-policy-pre-launch-reports--compliance)

---

## 1. App Bundles (AAB) & Play App Signing

### Android App Bundle (`.aab`) vs `.apk`
- **APK:** A monolithic package containing resources and native libraries (`.so`) for all screen densities, languages, and ABIs unless manually split.
- **AAB (Mandatory since August 2021 for new Google Play apps):** A publishing-only format containing compiled code and resources. Google Play's **Dynamic Delivery** uses `bundletool` on the Play Store backend to generate and serve compact, device-specific APKs (split by ABI, screen density, and locale) and supports **Play Feature Delivery** / **Play Asset Delivery**.

### Play App Signing (Upload Key vs App Signing Key)
> **Critical Interview Fact:** You **cannot** upload an unsigned AAB/APK when using Play App Signing!

1. **Upload Key (Held by You / CI):** You **must digitally sign your `.aab`** with your private **upload key** before uploading it to the Play Console. Google Play verifies your identity with the upload key, strips it, and re-signs the generated distribution APKs with the **App Signing Key**.
2. **App Signing Key (Managed by Google Play):** Held securely in Google's infrastructure. If your upload key is lost or compromised, you can request an **upload key reset** in Play Console without losing app update continuity!

---

## 2. Release Tracks, Staged Rollouts & Rollbacks

- **Release Tracks:**
  - **Internal Testing:** Fast distribution (minutes) to up to 100 internal testers without full store review.
  - **Closed Testing (Alpha) & Open Testing (Beta):** Larger opt-in or invite-only cohorts before production. Note: For personal developer accounts created after **November 13, 2023**, Google Play requires running a closed test with at least **12 testers opted in continuously for 14 days** before applying for production access.
  - **Production (Staged Rollouts):** Roll out to a small percentage (e.g., `1%` -> `5%` -> `20%` -> `50%` -> `100%`) while monitoring crash/ANR spikes.
- **Handling a Faulty Release:**
  1. Immediately **Halt Rollout** in Play Console so no additional users receive the broken version.
  2. Fix the regression, **increment `versionCode`** (Play Console never allows downgrading `versionCode` to an older build—even a rollback must ship as a higher `versionCode`), and release the patched/reverted build.

---

## 3. Android Vitals & Bad Behavior Thresholds

Google Play **Android Vitals** monitors real-world app stability and battery health. Exceeding Play's **bad behavior thresholds** can trigger store listing warnings and reduce app discoverability/ranking:

| Core Vital Metric | Overall Bad Behavior Threshold | Per-Phone-Model Threshold |
| :--- | :---: | :---: |
| **User-Perceived Crash Rate** | **1.09%** of daily active users | **8%** |
| **User-Perceived ANR Rate** | **0.47%** of daily active users | **8%** |

- Always upload **R8/ProGuard `mapping.txt`** and native debug symbols (`.so` symbols) per release so Play Console deobfuscates crash and ANR stack traces accurately.

---

## 4. In-App Updates, Play Integrity & Play Billing

### In-App Updates (`AppUpdateManager`)
Use the **Play In-App Updates** library (`com.google.android.play:app-update-ktx`) to prompt users on older versions:
- **Flexible (`AppUpdateType.FLEXIBLE`):** Downloads in the background while the user keeps using the app; prompts to restart (`completeUpdate()`) when ready. Best for non-critical feature updates.
- **Immediate (`AppUpdateType.IMMEDIATE`):** Full-screen blocking UI that downloads, installs, and restarts the app. Best for critical security fixes or breaking API deprecations.

### Play Integrity API (Replacing Deprecated SafetyNet)
Play Integrity supplies app, licensing and device verdicts. Verify the response on your backend and combine applicable signals with account and transaction checks before deciding how to handle a request.

### Google Play Billing Library

Play-distributed apps generally use Google Play Billing for in-app digital goods and subscriptions. Check the current Payments policy for exceptions and eligible alternative billing programs in each market.
Verify the purchase and entitlement on the backend. Never grant or acknowledge a `PENDING` purchase. The standard three-day acknowledgement window begins when the purchase becomes `PURCHASED`. Grant the entitlement once, then acknowledge or consume as appropriate. Use real-time developer notifications to trigger backend reconciliation.

---

## 5. Target SDK Policy, Pre-Launch Reports & Compliance

- **Annual Target API Level Policy:** New apps and app updates must target within **1 year** of the latest major Android OS release (effective **August 31, 2025**: API 35+; effective **August 31, 2026**: **API 36+** for mobile apps, with Wear OS / Automotive targeting API 35+ and Android TV / Android XR targeting API 34+; extensions through **November 1** are available upon request in Play Console). Existing apps must meet the minimum discoverability threshold (**API 35+** effective August 31, 2026) to remain discoverable on newer Android OS devices.
- **16 KB page sizes:** Apps with native libraries (`.so`) targeting Android 15 (API 35+) must support **16 KB memory page sizes** on 64-bit devices (built with AGP 8.5.1+ and NDK r28+, with ELF segment alignment and uncompressed ZIP alignment verified); Google Play policy blocks non-compliant API 35+ updates starting **February 1, 2027**.
- **Pre-Launch Reports:** Automated Firebase Test Lab crawls on real devices detect crashes, layout overlaps, accessibility warnings, and security flags before production rollout.
- **Data Safety, Permissions & Foreground Services:** Accurately declare collected/shared data types in Play Console's Data Safety section, and submit Console declarations justifying sensitive permissions (e.g., `ACCESS_BACKGROUND_LOCATION`, `READ_MEDIA_*`, `USE_FULL_SCREEN_INTENT`) as well as declared foreground service types (`FOREGROUND_SERVICE_*`) during review.
