# 🗄️ Chapter 07: Data Persistence & Storage
> **Targeted for Mid to Staff iOS Engineers**  
> **Core Focus:** UserDefaults, Keychain Services & Secure Enclave, SQLite/GRDB, Core Data Concurrency, SwiftData (iOS 17+), and Caching Strategies.

![Persistence](https://img.shields.io/badge/Chapter-07_Persistence-orange?style=for-the-badge&logo=apple&logoColor=white)

---

## 📖 Chapter Guide

| Order | Topic | Description |
| :---: | :--- | :--- |
| **01** | **[UserDefaults & AppStorage](./01_userdefaults.md)** | Appropriate usage limits, plaintext storage caveats, performance pitfalls, and why `synchronize()` is deprecated. |
| **02** | **[Keychain Services](./02_keychain.md)** | Secure item storage, Keychain Groups for app sharing, and biometric access controls (`.userPresence`, `.biometryCurrentSet`, `.biometryAny`). |
| **03** | **[SQLite & Raw Storage](./03_sqlite.md)** | SQLite vs. Core Data trade-offs, GRDB / SQLite.swift / FMDB, and Write-Ahead Logging (WAL) mode. |
| **04** | **[Core Data Deep Dive](./04_coredata.md)** | Core Data Stack, background contexts (`performBackgroundTask`), faulting, batching, and lightweight/heavyweight migrations. |
| **05** | **[SwiftData (iOS 17+)](./05_swiftdata.md)** | `@Model` macro, `ModelContainer`, `ModelContext`, reactive `@Query`, and multi-threaded `ModelActor` synchronization. |
| **06** | **[Caching Strategies](./06_caching_strategies.md)** | Two-level memory/disk caching, `NSCache` vs `Dictionary`, `URLCache`, and TTL expiration. |

---

[⬅️ Back to iOS Master Hub](../README.md)
