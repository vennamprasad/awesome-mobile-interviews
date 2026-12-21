# OWASP Mobile Top 10 (2024) Implementation Checklist

## M1: Improper Credential Usage
- [ ] Never hardcode API secrets, signing keys, or credentials in client source code
- [ ] Use short-lived OAuth 2.0 + PKCE tokens issued by the backend
- [ ] Protect sensitive keys with Android Keystore / iOS Keychain

## M2: Inadequate Supply Chain Security
- [ ] Vet third-party SDKs and pin dependency versions/checksums (Gradle dependency verification)
- [ ] Monitor CVEs (Dependabot, OWASP Dependency-Check) and sign release builds in protected CI/CD

## M3: Insecure Authentication/Authorization
- [ ] Implement multi-factor / step-up authentication for sensitive actions
- [ ] Bind biometric authentication cryptographically with `CryptoObject` (`BiometricPrompt`)
- [ ] Enforce authorization checks server-side (never rely on client-only UI gates or IDOR-prone IDs)
- [ ] Implement session timeouts, token rotation, and server-side revocation on logout

## M4: Insufficient Input/Output Validation
- [ ] Validate all Deep Links, App Links, WebView inputs, and IPC (`Intent` extras)
- [ ] Avoid `addJavascriptInterface` / DOM injection risks and disable unsafe WebView file access

## M5: Insecure Communication
- [ ] Enforce TLS 1.2+/1.3 (`cleartextTrafficPermitted="false"`)
- [ ] Validate server certificates and configure Network Security Config (`<pin-set>` with backup pin + expiry)
- [ ] Sign critical requests with nonce/timestamp where required

## M6: Inadequate Privacy Controls
- [ ] Request least-privilege runtime permissions with user-facing rationale
- [ ] Redact PII from production logs, crash breadcrumbs, screenshots (`FLAG_SECURE`), and clipboard (`EXTRA_IS_SENSITIVE`)

## M7: Insufficient Binary Protections
- [ ] Enable R8 code shrinking, optimization, and obfuscation in release builds
- [ ] Pair client integrity checks (`Play Integrity API`, signature verification) with server-side enforcement

## M8: Security Misconfiguration
- [ ] Set `android:exported="false"` on non-public Activities, Services, Receivers, and Providers
- [ ] Disable `android:debuggable`, remove test endpoints, and review `android:allowBackup` / backup extraction rules

## M9: Insecure Data Storage
- [ ] Encrypt sensitive local preferences/files using Jetpack DataStore + Google Tink (or Android Keystore) *(replacing deprecated `EncryptedSharedPreferences`/`EncryptedFile`)*
- [ ] Use `sqlcipher-android` (`SupportOpenHelperFactory`) for encrypted SQLite/Room databases
- [ ] Zeroize sensitive transient secrets (`CharArray`/`ByteArray`) after use

## M10: Insufficient Cryptography
- [ ] Use AEAD ciphers (`AES-256-GCM`), SHA-256+, and `SecureRandom` with unique IVs per encryption
- [ ] Store encryption keys in hardware-backed Android Keystore / StrongBox rather than hardcoded keys or custom crypto
