## 📊 Compliance & Standards

### OWASP Mobile Top 10 (2024) Checklist

- **M1 (Improper Credential Usage):** Never hardcode secrets; protect keys in Android Keystore and obtain short-lived tokens dynamically.
- **M2 (Inadequate Supply Chain Security):** Vet SDKs, verify Gradle dependency checksums, and protect release signing keys.
- **M3 (Insecure Authentication/Authorization):** Bind biometrics with per-operation `CryptoObject`, manage session timeouts, and validate authorization server-side.
- **M4 (Insufficient Input/Output Validation):** Sanitize deep links, WebViews, and Intent extras.
- **M5 (Insecure Communication):** Enforce TLS 1.2+/1.3, certificate pinning (`network_security_config.xml`), and signed requests.
- **M6 (Inadequate Privacy Controls):** Minimize permissions and PII in logs, backups, screenshots (`FLAG_SECURE`), and clipboard (`EXTRA_IS_SENSITIVE`).
- **M7 (Insufficient Binary Protections):** Enable R8 shrinking/obfuscation, integrity checks (`Play Integrity API`), and tamper detection.
- **M8 (Security Misconfiguration):** Lock `android:exported="false"`, disable debug flags in release, and restrict backup extraction.
- **M9 (Insecure Data Storage):** Use Jetpack DataStore + Google Tink (`Aead`) and `sqlcipher-android` *(avoid deprecated `EncryptedSharedPreferences`/`EncryptedFile`)*; zeroize transient secrets.
- **M10 (Insufficient Cryptography):** Use `AES-256-GCM`, `SHA-256+`, `SecureRandom`, and Keystore-backed key rotation.

### PCI DSS Compliance

```kotlin
/**
 * PCI DSS Requirements for Mobile Banking Apps
 */

// Requirement 3: Protect stored cardholder data
object PCIDSSCompliance {
    
    // 3.1: Keep cardholder data storage to a minimum
    fun minimizeDataStorage() {
        // Store only PAN (masked), never CVV/CVC
        // Delete data when no longer needed
    }
    
    // 3.4: Render PAN unreadable
    fun maskPAN(pan: String): String {
        val digitsOnly = pan.filter { it.isDigit() }
        require(digitsOnly.length >= 12) { "Invalid PAN length" }
        val firstSix = digitsOnly.substring(0, 6)
        val lastFour = digitsOnly.substring(digitsOnly.length - 4)
        val masked = "*".repeat(digitsOnly.length - 10)
        return "$firstSix$masked$lastFour"
    }
    
    // 3.5: Document and implement procedures to protect keys
    class KeyProtectionProcedures {
        // Store keys in Android Keystore
        // Implement key rotation
        // Use separate keys for different purposes
        // Never log or display keys
    }
    
    // Requirement 4: Encrypt transmission of cardholder data
    fun enforceEncryption() {
        // Use TLS 1.3
        // Implement certificate pinning
        // Encrypt sensitive data before transmission
    }
    
    // Never store sensitive authentication data after authorization
    val prohibitedData = listOf(
        "Full track data (magnetic-stripe data or equivalent)",
        "CAV2/CVC2/CVV2/CID",
        "PIN/PIN Block"
    )
}
```
