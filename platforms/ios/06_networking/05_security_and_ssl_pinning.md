# 🔒 iOS Network Security, SSL Pinning & Token Refresh Architecture
> **Targeted for Senior, Staff, and Lead iOS Engineers**  
> **Core Focus:** Certificate vs Public Key Pinning via `URLSessionDelegate`, App Transport Security (ATS), OAuth2 Refresh Race Conditions with Swift Actors, and Secure Token Storage.

![iOS](https://img.shields.io/badge/Platform-iOS_Networking-000000?style=for-the-badge&logo=apple&logoColor=white)
![Security](https://img.shields.io/badge/Security-SSL_Pinning-red?style=for-the-badge&logo=apple&logoColor=white)
![Networking](https://img.shields.io/badge/Networking-URLSession-blue?style=for-the-badge)

---

## 📖 Table of Contents
- [1. Threat Model & Man-In-The-Middle (MITM) Attacks](#1-threat-model--man-in-the-middle-mitm-attacks)
- [2. Certificate Pinning vs. Public Key Pinning](#2-certificate-pinning-vs-public-key-pinning)
- [3. Complete Native SSL Pinning Implementation in `URLSessionDelegate`](#3-complete-native-ssl-pinning-implementation-in-urlsessiondelegate)
- [4. App Transport Security (ATS) Deep Dive](#4-app-transport-security-ats-deep-dive)
- [5. Concurrency Race Condition: OAuth2 Token Refresh with Swift Actors](#5-concurrency-race-condition-oauth2-token-refresh-with-swift-actors)
- [6. Storing Sensitive Secrets (Keychain & Secure Enclave)](#6-storing-sensitive-secrets-keychain--secure-enclave)
- [7. Staff-Level Interview Questions & Traps](#7-staff-level-interview-questions--traps)

---

## 1. Threat Model & Man-In-The-Middle (MITM) Attacks

By default, an iOS device trusts any SSL/TLS certificate signed by a Root Certificate Authority (CA) installed in the iOS trust store.

If an attacker:
1. Convinces a user to install a malicious root certificate (e.g. via corporate MDM profiles or proxy apps like Charles Proxy / Proxyman), or
2. A commercial CA is compromised,

The attacker can intercept, read, and tamper with all HTTPS traffic between the iOS app and the backend.

```mermaid
sequenceDiagram
    participant App as iOS Client
    participant Proxy as Attacker / Proxy (Charles / Burp)
    participant Server as Backend API

    App->>Proxy: Client Hello (TLS Handshake)
    Proxy->>App: Attacker Fake Certificate (Signed by custom CA installed on device)
    Note over App: Without SSL Pinning: App TRUSTS fake cert! Traffic exposed!
    Note over App: With SSL Pinning: Public Key does not match bundled key!
    App-->>Proxy: TLS Handshake REJECTED (Authentication Failed)
```

---

## 2. Certificate Pinning vs. Public Key Pinning

| Strategy | What is pinned? | Rotation considerations |
| :--- | :--- | :--- |
| **Certificate pinning** | The exact certificate or its trusted representation. | A certificate change can break connections until the app's pins are updated; plan and test rotation before expiry. |
| **Public-key pinning** | A hash of the Subject Public Key Info (SPKI). | Can tolerate certificate renewal when the public key stays the same, but key replacement still requires coordinated rotation and backup pins. |

> App-level pinning is configured by the client and is distinct from HPKP, the deprecated HTTP Public Key Pinning response header. Pinning adds operational and lockout risk; validate whether it is appropriate for the app's threat model and maintain a tested recovery plan.

---

## 3. Complete Native SSL Pinning Implementation in `URLSessionDelegate`

```swift
import Foundation
import CryptoKit
import Security

final class PinnedSessionDelegate: NSObject, URLSessionDelegate {

    // Pre-calculated SHA-256 hash of the server's Subject Public Key Info (SPKI)
    private let pinnedPublicKeyHash = "d6w...example_base64_sha256_hash..."

    func urlSession(
        _ session: URLSession,
        didReceive challenge: URLAuthenticationChallenge,
        completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void
    ) {
        // 1. Verify challenge is for Server Trust
        guard challenge.protectionSpace.authenticationMethod == NSURLAuthenticationMethodServerTrust,
              let serverTrust = challenge.protectionSpace.serverTrust else {
            completionHandler(.cancelAuthenticationChallenge, nil)
            return
        }

        // 2. Evaluate standard system trust policy first
        var error: CFError?
        let isTrusted = SecTrustEvaluateWithError(serverTrust, &error)
        guard isTrusted else {
            completionHandler(.cancelAuthenticationChallenge, nil)
            return
        }

        // 3. Extract Certificate Chain
        guard let certificateChain = SecTrustCopyCertificateChain(serverTrust) as? [SecCertificate],
              let leafCertificate = certificateChain.first,
              let serverPublicKey = SecCertificateCopyKey(leafCertificate) else {
            completionHandler(.cancelAuthenticationChallenge, nil)
            return
        }

        // 4. Extract Public Key Data, Prepend SPKI ASN.1 Header, and Compute Base64 SHA-256
        guard let publicKeyData = SecKeyCopyExternalRepresentation(serverPublicKey, nil) as Data?,
              let spkiHeader = spkiHeader(for: serverPublicKey) else {
            completionHandler(.cancelAuthenticationChallenge, nil)
            return
        }

        let spkiData = spkiHeader + publicKeyData
        let computedHash = Data(SHA256.hash(data: spkiData)).base64EncodedString()

        // 5. Compare with Pinned Hash
        if computedHash == pinnedPublicKeyHash {
            completionHandler(.useCredential, URLCredential(trust: serverTrust))
        } else {
            // Pinning mismatch - possible MITM attack!
            completionHandler(.cancelAuthenticationChallenge, nil)
        }
    }

    private func spkiHeader(for key: SecKey) -> Data? {
        guard let attributes = SecKeyCopyAttributes(key) as? [CFString: Any],
              let keyType = attributes[kSecAttrKeyType] as? String,
              let keySize = attributes[kSecAttrKeySizeInBits] as? Int else {
            return nil
        }
        switch (keyType, keySize) {
        case (kSecAttrKeyTypeECSECPrimeRandom as String, 256):
            // ASN.1 SPKI header for EC P-256 (secp256r1)
            return Data([
                0x30, 0x59, 0x30, 0x13, 0x06, 0x07, 0x2A, 0x86,
                0x48, 0xCE, 0x3D, 0x02, 0x01, 0x06, 0x08, 0x2A,
                0x86, 0x48, 0xCE, 0x3D, 0x03, 0x01, 0x07, 0x03,
                0x42, 0x00
            ])
        case (kSecAttrKeyTypeRSA as String, 2048):
            // ASN.1 SPKI header for RSA 2048-bit
            return Data([
                0x30, 0x82, 0x01, 0x22, 0x30, 0x0D, 0x06, 0x09,
                0x2A, 0x86, 0x48, 0x86, 0xF7, 0x0D, 0x01, 0x01,
                0x01, 0x05, 0x00, 0x03, 0x82, 0x01, 0x0F, 0x00
            ])
        default:
            return nil
        }
    }
}
```

---

## 4. App Transport Security (ATS) Deep Dive

ATS enforces strict connection standards:
- TLS 1.2 or TLS 1.3 only.
- Strong ciphers with **Forward Secrecy** (e.g. ECDHE_RSA_WITH_AES_128_GCM_SHA256).
- SHA-256 or better fingerprinting.

### Proper `Info.plist` Configuration (Instead of disabling globally):
```xml
<!-- ❌ NEVER do this in production: -->
<!-- <key>NSAllowsArbitraryLoads</key><true/> -->

<!-- ✅ DO THIS: Target only specific legacy domains (avoid deprecated NSTemporaryException* keys): -->
<key>NSAppTransportSecurity</key>
<dict>
    <key>NSExceptionDomains</key>
    <dict>
        <key>legacy-staging.example.com</key>
        <dict>
            <key>NSIncludesSubdomains</key>
            <true/>
            <key>NSExceptionAllowsInsecureHTTPLoads</key>
            <true/>
        </dict>
    </dict>
</dict>
```

---

## 5. Concurrency Race Condition: OAuth2 Token Refresh with Swift Actors

When an access token expires, multiple parallel network requests (e.g. fetching Profile, Notifications, Cart) will return `401 Unauthorized` simultaneously. 

Without synchronization, the app triggers **3 simultaneous refresh token calls**, invalidating single-use refresh tokens and logging the user out.

```mermaid
sequenceDiagram
    participant ReqA as Request A (Profile)
    participant ReqB as Request B (Cart)
    participant Manager as TokenManager (Actor)
    participant AuthAPI as Auth Server

    ReqA->>Manager: refreshToken()
    Note over Manager: Initiates refresh task...
    ReqB->>Manager: refreshToken()
    Note over Manager: Reuses running refresh task! Does NOT send 2nd HTTP request!
    Manager->>AuthAPI: POST /oauth/token (refresh)
    AuthAPI-->>Manager: New Token: Bearer XYZ
    Manager-->>ReqA: New Token: Bearer XYZ
    Manager-->>ReqB: New Token: Bearer XYZ
```

### Complete Swift Actor Token Refresh Engine:

```swift
actor TokenManager {
    private var accessToken: String?
    private var accessTokenExpiresAt: Date?
    private var refreshTokenValue: String?
    private var refreshTask: Task<String, Error>?

    func validToken(forceRefreshAfterUnauthorized failedToken: String? = nil) async throws -> String {
        // If a refresh is already in-flight, await the SAME task
        if let existingTask = refreshTask {
            return try await existingTask.value
        }

        if let token = accessToken,
           token != failedToken,
           !isExpired() {
            return token
        }

        // Launch refresh task cooperatively
        let task = Task<String, Error> {
            defer { refreshTask = nil } // Clear task when completed
            return try await performNetworkTokenRefresh(using: refreshTokenValue)
        }

        refreshTask = task
        return try await task.value
    }

    private func performNetworkTokenRefresh(using currentRefreshToken: String?) async throws -> String {
        // HTTP Call to /oauth/token using currentRefreshToken
        let newToken = "new_bearer_token_abc123"
        self.accessToken = newToken
        self.accessTokenExpiresAt = Date().addingTimeInterval(3600)
        return newToken
    }

    private func isExpired() -> Bool {
        guard let expiresAt = accessTokenExpiresAt else { return true }
        return Date() >= expiresAt
    }
}
```

---

## 6. Storing Sensitive Secrets (Keychain & Secure Enclave)

- **Hardcoded API Keys in Binary:** Easily extracted in 30 seconds using `strings MyApp.app/MyApp` or Mach-O disassemblers (Hopper / Ghidra).
- **UserDefaults:** Stored in plaintext `.plist` on disk. Accessible via iTunes backup or rooted/jailbroken devices.
- **Keychain Services:** Hardware-encrypted using AES-256 with keys stored in the **Secure Enclave**.
  - Accessible only when device is unlocked (`kSecAttrAccessibleWhenUnlockedThisDeviceOnly`).
  - Supports biometric requirement (`SecAccessControlCreateFlags.biometryAny`).

---

## 7. Staff-Level Interview Questions & Traps

### Q1. What happens if a pinned certificate expires in production before users update the app?
**Answer:**  
Every network request to that domain will fail with an authentication challenge error, rendering the app unusable.  
**Mitigation Strategy:**
1. **Always Pin Backup Keys:** Bundle at least **two** public key hashes in the app: the active primary key and a cold standby backup key stored securely in an offline vault. If the primary key is compromised or rotated, the server switches to the backup key without requiring a mobile app emergency release.
2. **Remote Config Kill-Switch:** Maintain a secure fallback channel that can temporarily disable pinning or update pinned hashes in an emergency.

### Q2. How do you bypass SSL Pinning during penetration testing?
**Answer:**  
Security researchers use runtime instrumentation tools like **Frida** or **Objection** to hook into `SecTrustEvaluateWithError` or `urlSession(_:didReceive:completionHandler:)` and force the function to return `true`. To counter this in banking and security-critical apps, developers implement runtime integrity checks, symbol obfuscation, and jailbreak detection heuristics.
