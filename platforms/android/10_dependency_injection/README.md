# 💉 Dependency Injection in Android (Hilt, Dagger & Koin)
> **Targeted for Mid to Staff Android Engineers**  
> **Core Focus:** Dependency Inversion Principle, Compile-Time Code Generation (Hilt/Dagger via KSP), Kotlin-Native DI (Koin DSL & Koin Annotations), and Scoping Lifecycles.

![Dependency Injection](https://img.shields.io/badge/DI-Hilt_%26_Dagger-brightgreen?style=for-the-badge&logo=android)

---

## 📖 Chapter Guides

| Framework | Deep Dive Guide | Type | Best Used For |
| :--- | :--- | :--- | :--- |
| **Hilt** | **[Hilt Architecture](./Hilt/01_hilt.md)** | Compile-Time Code Generation (KSP / kapt) | Official standard for native Android; automatic Android lifecycle scoping (`@Singleton`, `@ActivityRetainedScoped`, `@ViewModelScoped`, `@HiltWorker`). |
| **Dagger 2** | **[Dagger 2 Mastery](./Dagger/01_dagger.md)** | Compile-Time Code Generation (KSP / kapt) | Pure Java/Kotlin modules, custom subcomponent graphs, multi-binding plugin architectures. |
| **Koin** | **[Koin DI & Annotations](./Koin/01_koin.md)** | Kotlin DSL / Optional KSP Annotations | Kotlin Multiplatform (KMP), fast build times, optional compile-time verification (`verify()` / `KOIN_CONFIG_CHECK`). |

---

[⬅️ Back to Android Master Hub](../README.md)
