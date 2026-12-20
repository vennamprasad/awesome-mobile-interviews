# 🔑 Keychain Services
> **Targeted for Senior iOS Developers**
> **Note:** Secure storage for secrets.

![Keychain](https://img.shields.io/badge/Storage-Keychain-black?style=for-the-badge&logo=apple&logoColor=white)

---

## 📖 Table of Contents
- [Q1. How is Keychain different from UserDefaults?](#q1-how-is-keychain-different-from-userdefaults)
- [Q2. How to use it?](#q2-how-to-use-it)
- [Q3. Sharing Keychain between apps?](#q3-sharing-keychain-between-apps)
- [Q4. Biometric Protection?](#q4-biometric-protection)

---

### Q1. How is Keychain different from UserDefaults?

**Answer:**
- **Encrypted**: Data is encrypted by the OS.
- **Persistent**: Persists by default even after the app is uninstalled and reinstalled.
- **Secure**: Designed for Passwords, Certificates, and Tokens.

### Q2. How to use it?

**Answer:**
The native C-API is complex (`SecItemAdd`, `SecItemCopyMatching`).
Most developers use wrappers like `Valet`, `KeychainAccess`, or `KeychainSwift` for a Swift-friendly API.

### Q3. Sharing Keychain between apps?

**Answer:**
Yes, via **Keychain Groups**.
If two apps share the same App ID Prefix (Team ID) and have the entitlement for the same Keychain Group, they can read each other's secrets. Essential for SSO (Single Sign On) between a suite of apps.

### Q4. Biometric Protection?

**Answer:**
You can set an access control flag like `.userPresence` (biometry **or** device passcode fallback) or `.biometryCurrentSet` / `.biometryAny` (strictly requires Face ID / Touch ID).
