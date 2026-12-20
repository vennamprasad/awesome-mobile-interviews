# 📜 Certificates & Profiles
> **Targeted for iOS Developers**
> **Note:** Signing, Entitlements, and Provisioning.

![Signing](https://img.shields.io/badge/Distribution-Signing-yellow?style=for-the-badge&logo=apple&logoColor=white)

---

## 📖 Table of Contents
- [Q1. The Triangle of Signing?](#q1-the-triangle-of-signing)
- [Q2. Development vs Distribution Certificate?](#q2-development-vs-distribution-certificate)
- [Q3. What happens when a Profile expires?](#q3-what-happens-when-a-profile-expires)
- [Q4. Automatic Signing?](#q4-automatic-signing)

---

### Q1. The Triangle of Signing?

**Answer:**
1.  **Who** (Certificate): Identifies the Developer/Team. (Private Key).
2.  **What** (App ID): Identifies the App (Bundle ID).
3.  **Where** (Device): Identifies allowed devices (UDIDs) - *Only for Dev/AdHoc builds*.
The **Provisioning Profile** binds these three together.

### Q2. Development vs Distribution Certificate?

**Answer:**
- **Development**: Used to run app on your phone during debugging.
- **Distribution**: **Apple Distribution** (used for App Store, TestFlight, and Ad Hoc builds) or **In-House Distribution** (Apple Developer Enterprise Program). Apps signed for distribution cannot be attached to with Xcode's debugger.

### Q3. What happens when a Profile expires?

**Answer:**
- **Development**: App crashes on launch.
- **Enterprise**: App crashes on launch.
- **App Store**: Nothing. Apple re-signs the app on their server. The expiration only matters *at the moment of upload*.

### Q4. Automatic Signing?

**Answer:**
Xcode manages the creation of Certificates and Profiles for you. It simplifies the process but can cause "Revocation" headaches if multiple team members hit "Reset" buttons.
**Recommendation**: Use **Fastlane Match** to share one set of keys/profiles via Git.
