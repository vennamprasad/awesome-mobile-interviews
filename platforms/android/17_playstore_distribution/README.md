# 🛒 Google Play Store & Android App Distribution

> **Master the release lifecycle, Google Play Console, Android App Bundles (AAB), Play Feature Delivery, Android Vitals, and policy compliance.**

![PlayStore](https://img.shields.io/badge/Store-Google_Play-414141?style=for-the-badge&logo=googleplay)
![Distribution](https://img.shields.io/badge/Format-Android_App_Bundle-3DDC84?style=for-the-badge&logo=android)
![Vitals](https://img.shields.io/badge/Quality-Android_Vitals-blue?style=for-the-badge)

---

## 📖 Chapter Index

- **[Google Play Store & Console Interview Guide](./01_playstore_and_console.md)**
  - **1. General Play Store Questions:** Developer account setup, publishing process, APK vs AAB, Play App Signing, and version code vs version name management.
  - **2. Console-Specific Deep Dives:** Release tracks (Internal, Closed Alpha/Beta, Open Testing, Production), Staged Rollouts (incremental percentages, pausing rollouts), and In-App Updates API (Immediate vs Flexible flows).
  - **3. Advanced Scenarios & Android Vitals:** User-perceived ANR rate threshold (< 0.47% overall, < 8% per-device), user-perceived crash rate threshold (< 1.09% overall, < 8% per-device), target API level enforcement timelines, 16 KB page-size alignment, and Google Play Policy compliance.

---

## 🚀 Key Release & Delivery Concepts

| Concept | What It Does | Why It Matters |
| :--- | :--- | :--- |
| **Android App Bundle (.aab)** | Publishes compiled code and resources; Google Play generates split APKs tailored to user device ABI, screen density, and language. | Reduces user download size compared to monolithic APKs and increases base compressed download limit to 200 MB. |
| **Play App Signing** | Google securely stores and manages the app signing key in Google Cloud KMS and verifies releases using your public upload certificate. | Protects against losing your app signing key (you hold the private upload key locally); enables Play Feature Delivery. |
| **Android Vitals** | Play monitors stability and responsiveness. | Exceeding a bad behavior threshold may reduce visibility or trigger a listing warning. |
| **Staged Rollout** | Gradually increase update exposure from a small percentage toward all users. | Can reduce the blast radius while monitoring production crashes and health metrics. |
