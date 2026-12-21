# 🛡 OWASP Mobile Top 10 & Security Essentials
> **Focus:** Common Vulnerabilities, Secure Storage, and Networking.

![Security](https://img.shields.io/badge/Topic-Security-red?style=for-the-badge)
![OWASP](https://img.shields.io/badge/Standard-OWASP-black?style=for-the-badge)

---

## 📖 Table of Contents
- [1. OWASP Mobile Top 10 (2024 Summary)](#1-owasp-mobile-top-10)
- [2. M1: Improper Credential Usage & Platform Risks](#2-m1-improper-credential-usage--platform-risks)
- [3. M9: Insecure Data Storage](#3-m9-insecure-data-storage)
- [4. M5: Insecure Communication](#4-m5-insecure-communication)
- [5. M3: Insecure Authentication](#5-m3-insecure-authentication)

---

## 1. OWASP Mobile Top 10

The Open Web Application Security Project (**OWASP Mobile Top 10 — 2024**) categorizes the top mobile security risks:

1. **M1: Improper Credential Usage:** Hardcoded secrets, insecure API keys, and mishandled tokens.
2. **M2: Inadequate Supply Chain Security:** Untrusted third-party SDKs, tampered builds, and unverified dependencies.
3. **M3: Insecure Authentication/Authorization:** Broken biometric checks, weak session validation, IDOR.
4. **M4: Insufficient Input/Output Validation:** Injection flaws, unsafe deep links, WebView XSS.
5. **M5: Insecure Communication:** Cleartext HTTP, accepting untrusted/self-signed TLS certs.
6. **M6: Inadequate Privacy Controls:** Over-privileged permissions, PII leaks in logs/clipboards.
7. **M7: Insufficient Binary Protections:** Missing R8 obfuscation, tamper/debug/repackaging exposure.
8. **M8: Security Misconfiguration:** `exported="true"` components, debuggable release flags, loose backups.
9. **M9: Insecure Data Storage:** Sensitive tokens/passwords in plain `SharedPreferences`/`UserDefaults` or unencrypted files.
10. **M10: Insufficient Cryptography:** Weak ciphers/hashes (`MD5`/`SHA-1`), static IVs, broken key management.

---

## 2. M1: Improper Credential Usage & Platform Risks

**Risk:** Hardcoding credentials or misusing Android Intents, iOS URL Schemes, or Permissions (`M8` Misconfiguration).
*   **Example:** Hardcoding an API secret in client source, or making an Activity `exported="true"` that accepts sensitive data, allowing a malicious app to trigger it.
*   **Fix:**
    *   Keep sensitive credentials on the backend (use short-lived OAuth tokens on-device).
    *   Set `exported="false"` unless explicitly required, validate incoming Intent/URL inputs, and follow least-privilege permissions.

---

## 3. M9: Insecure Data Storage

**Risk:** Storing sensitive data (Tokens, Passwords, PII) in plain text.
*   **Vulnerability:**
    *   Android `SharedPreferences` (XML).
    *   iOS `UserDefaults` (Plist).
    *   Internal/External SD Card storage.
    *   Hardcoded Strings in Code.

**Fix:**
*   **Android:** Use **Android Keystore + Jetpack DataStore with Google Tink** *(note: `EncryptedSharedPreferences` in `androidx.security:security-crypto` is deprecated)*.
*   **iOS:** Use `Keychain` (Encrypted wrapper).
*   **Database:** Use `sqlcipher-android` (`SupportOpenHelperFactory`) for Room encryption.

---

## 4. M5: Insecure Communication

**Risk:** Man-in-the-Middle (MITM) attacks.
*   **Example:** Accepting any SSL certificate (Self-signed) in production code to make testing easier.

**Fix:**
1.  **HTTPS Everywhere:** Never use HTTP.
2.  **SSL Pinning:** Hardcode the hash of the server's certificate public key in the app. If the cert changes (hacker intercept), connection drops.
    *   *Android:* Network Security Config (`res/xml/network_security_config.xml`).
    *   *iOS:* Check `SecTrust` in URLSession delegate or use TrustKit.

---

## 5. M3: Insecure Authentication

**Risk:** Trusting the client-side too much.
*   **Example:** "Unlock App with FaceID".
    *   *Bad:* App checks FaceID -> Returns `True` -> App unlocks. (Hacker can hook the boolean return).
    *   *Good:* FaceID releases a generic encryption key from the hardware enclave that decrypts the local session token.

**Best Practice:**
*   Never store PINs locally if possible.
*   Biometrics should unlock credentials, not just bypass UI screens.
