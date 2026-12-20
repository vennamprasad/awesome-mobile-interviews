# 📝 App Store Review
> **Targeted for iOS Developers**
> **Note:** Guidelines, Rejections, and Metadata.

![Review](https://img.shields.io/badge/Distribution-App_Store-blue?style=for-the-badge&logo=apple&logoColor=white)

---

## 📖 Table of Contents
- [Q1. Top reasons for Rejection?](#q1-top-reasons-for-rejection)
- [Q2. App Tracking Transparency (ATT)?](#q2-app-tracking-transparency-att)
- [Q3. Can I ask for an Expedited Review?](#q3-can-i-ask-for-an-expedited-review)
- [Q4. Developer Response?](#q4-developer-response)

---

### Q1. Top reasons for Rejection?

**Answer:**
1.  **Crashes**: App crashes on launch (reviewers test on iPad even if iPhone only!).
2.  **Incomplete Info**: Missing demo account credentials.
3.  **Guideline 2.1 (App Completeness)**: Placeholder content ("Lorem Ipsum") or broken flows.
4.  **Guideline 3.1.1 (Payments)**: Trying to unlock features without using In-App Purchase (IAP).
5.  **Privacy Policy**: Missing or invalid URL.

### Q2. App Tracking Transparency (ATT)?

**Answer:**
If you collect IDFA (Identifier for Advertisers) or share data with 3rd parties (Facebook SDK, Analytics), you **must** show the ATT prompt (`requestTrackingAuthorization`).
Failing to do so (or tracking before asking) causes rejection.

### Q3. Can I ask for an Expedited Review?

**Answer:**
Yes, but sparingly.
**Valid reasons**: Critical Bug Fix (fixing a crash for users), Sensitive Timing Event.
**Invalid reasoning**: "I forgot to submit yesterday."

### Q4. Developer Response?

**Answer:**
If rejected, you can communicate with App Review directly in App Store Connect (formerly Resolution Center). Often, clarifications ("This feature is hidden here...") can resolve the rejection without a new binary upload.
