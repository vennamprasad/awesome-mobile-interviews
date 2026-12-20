# 🏛️ Android Architecture Patterns & Clean Code
> **Targeted for Mid, Senior, and Staff Android Engineers**  
> **Core Focus:** Clean Architecture, MVI (Model-View-Intent), MVVM, MVP, and Multi-Module Scalability.

![Architecture](https://img.shields.io/badge/Architecture-Clean_%26_MVI-purple?style=for-the-badge&logo=android)

---

## 📖 Chapter Guides

| Pattern | Deep Dive Guide | Core Principles | Best Used For |
| :--- | :--- | :--- | :--- |
| **Clean Architecture** | **[Clean Architecture Android](./Clean/01_clean_architecture.md)** | Domain Use Cases, Repositories, Inversion of Control, multi-module boundaries, testability. | Large, long-term enterprise codebases. |
| **MVI** | **[MVI (Model-View-Intent)](./MVI/01_mvi.md)** | Unidirectional Data Flow (UDF), immutable State, user Intents, reducers & side effects (`Channel`/state). | Jetpack Compose applications. |
| **MVVM** | **[MVVM Architecture](./MVVM/01_mvvm.md)** | `ViewModel` surviving rotation, `StateFlow` UI emission (`collectAsStateWithLifecycle`), `SavedStateHandle`. | Standard modern Android apps. |
| **MVP** | **[MVP Architecture](./MVP/01_mvp.md)** | Passive View with Presenter interfaces & lifecycle attach/detach. | Legacy Android XML projects. |
| **MVC** | **[MVC Architecture](./MVC/01_mvc.md)** | Classic Controller pattern (Activity as Controller). | Historical reference & refactoring. |

---

> **Related Chapters:** [05. Jetpack Compose](../05_jetpack_compose/23_Architecture__Best_Practices.md) • [10. Dependency Injection](../10_dependency_injection/README.md) • [19. Android System Design](../19_system_design/README.md)

---

[⬅️ Back to Android Master Hub](../README.md)
