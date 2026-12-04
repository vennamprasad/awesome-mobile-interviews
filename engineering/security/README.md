# 🛡️ Mobile Security & Reverse Engineering Defense

> **A practical guide to mobile application security, OWASP Mobile Top 10, defense-in-depth patterns, and security testing.**

![Security](https://img.shields.io/badge/Security-OWASP_Mobile_Top_10-red?style=for-the-badge&logo=shield)
![Hardening](https://img.shields.io/badge/Approach-Defense_in_Depth-blue?style=for-the-badge)
![AntiTamper](https://img.shields.io/badge/Protection-Anti_Tamper-orange?style=for-the-badge)

---

## 📖 Module Contents

| Guide | Description | Target Level |
| :--- | :--- | :--- |
| **[01. OWASP Mobile Top 10](./01_OWASP_Mobile_Top_10.md)** | Core vulnerabilities (M1–M10), improper platform usage, insecure storage, cryptography flaws. | Mid / Senior |
| **[02. Reverse Engineering Defense](./02_Reverse_Engineering_Defense.md)** | R8/ProGuard obfuscation, root/jailbreak detection, Frida/Xposed hooks, dynamic instrumentation defense. | Senior / Staff |
| **[03. OWASP Implementation Checklist](./03_OWASP_Implementation_Checklist.md)** | Developer implementation checklist aligned with OWASP MASVS; verify the current standard version when applying it. | All Levels |
| **[04. Penetration Testing Checklist](./04_Penetration_Testing_Checklist.md)** | Static analysis, dynamic analysis, APK decompilation, network intercept testing, and report generation. | Senior / Lead |
| **[05. Screen Recording & Screenshot Defense](./05_Screen_Record_and_Screenshot_Defense.md)** | `FLAG_SECURE`, Jetpack Compose window flags, and sensitive-screen controls to evaluate against the app's threat model. | Mid / Senior |
| **[Security Controls for Financial Apps](./Banking_Grade_Security_Guide/README.md)** | 22-chapter guide to mobile security controls, including Keystore, hardware-backed keys, network security, and compliance considerations. | Staff / Architect |

---

## 🏛️ The Defense-in-Depth Security Matrix

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                       │
│  - FLAG_SECURE (restrict screenshot/recents capture)         │
│  - Screen tapjacking / Overlay protection (filterTouches)   │
│  - BiometricPrompt with CryptoObject (Keystore-backed)      │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│                    Application & Runtime                     │
│  - Integrity signals (e.g., Play Integrity)                  │
│  - Hook detection (Frida, Xposed, Substrate, ptrace)         │
│  - R8 Name Obfuscation + String/Flow obfuscation (DexGuard) │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│                     Data at Rest (Storage)                   │
│  - EncryptedSharedPreferences / Jetpack Security            │
│  - SQLCipher for SQLite / Room Database                     │
│  - Android Keystore / iOS Keychain (Secure Enclave)         │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│                    Data in Transit (Network)                │
│  - TLS 1.3 strict enforcement (disable plaintext HTTP)     │
│  - App-level pinning (platform trust configuration)          │
│  - Mutual TLS (mTLS) for high-security enterprise endpoints │
└─────────────────────────────────────────────────────────────┘
```

Device-integrity and root/jailbreak checks are risk signals, not reliable security boundaries. SafetyNet Attestation is retired; use current platform guidance such as Play Integrity where appropriate. HPKP was a deprecated web HTTP header, not a mobile app-pinning mechanism; app pinning should use platform-specific configuration and a tested key-rotation plan.

---

## 🎯 Top Interview Focus Areas

1. **Hardware-Backed Keystore vs SharedPreferences:** How keys are generated, stored in TEE/StrongBox, and never exposed in plaintext RAM.
2. **Frida Dynamic Hooking:** How attackers hook methods at runtime to bypass checks, and how native C/C++ checks detect hooked pointers and debuggers.
3. **SSL Pinning & Pin Rotation:** Public key hashes (`sha256/`) vs leaf certificates, backup pins, and handling expired certificates without app store updates.
4. **Platform Security Changes:** Check current Android target-SDK and OS requirements for intent handling, background execution, and dynamic code loading.
