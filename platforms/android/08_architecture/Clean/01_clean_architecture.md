# 🧼 Clean Architecture Interview Guide
> **Targeted for Senior & Staff Android Developer Roles**

![Clean Architecture](https://img.shields.io/badge/Architecture-Clean-blue?style=for-the-badge)
![Android](https://img.shields.io/badge/Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)

---

## 📘 Overview

**Clean Architecture** (introduced by Robert C. Martin) isolates core business rules from UI frameworks, databases, and network APIs using **Inversion of Control** and the **Dependency Rule**. On Android, it pairs naturally with Google's official App Architecture Guide (`UI` $\rightarrow$ optional `Domain` $\rightarrow$ `Data`) and Gradle multi-module boundaries.

---

## 🧱 Dependency Direction vs Runtime Data Flow

> **Critical Interview Distinction:** Source-code **dependencies always point inward** toward the `Domain` layer (`Data` depends on `Domain` interfaces, *not* vice versa), even though runtime data flows across the boundary via Dependency Inversion!

```mermaid
flowchart TD
    UI["UI & Presentation Layer<br/>(Compose / ViewModel)"] -->|"Depends on"| Domain["Domain Layer (Pure Kotlin)<br/>(Models, UseCases, Repository Interfaces)"]
    Data["Data Layer<br/>(Repository Impl, Room, Retrofit)"] -->|"Implements interfaces from"| Domain
    DI["DI Wiring (Hilt / Koin / Dagger)"] -.->|"Binds Data Impl to Domain Interface"| Data
```

---

## 🧩 Layers & Gradle Multi-Module Boundaries

| Layer | Gradle Module | Responsibility |
| :--- | :--- | :--- |
| **UI / Presentation** | `:feature:*` (Android Library) | Compose/View screens, `ViewModel`s, `UiState` mapping |
| **Domain (Optional)** | `:core:domain` (Pure Kotlin/JVM!) | Pure business rules, domain models, repository interfaces, UseCases (no Android SDK imports!) |
| **Data** | `:core:data` / `:core:network` / `:core:database` | Repository implementations, DTO $\leftrightarrow$ Domain mappers, Room DAOs, Retrofit/Ktor, DataStore |

---

## 🔐 Key Principles

- **Dependency Rule:** Inner layers (`:core:domain`) never import outer layers (no Room `@Entity`, Retrofit `@SerializedName`, or `android.*` dependencies in Domain).
- **Inversion of Control:** Domain defines `interface UserRepository`; Data implements `UserRepositoryImpl` and binds it via DI (`@Binds` in Hilt/Dagger).
- **Mapper Isolation:** Map network DTOs and Room Entities to Domain models inside the Data layer so backend schema changes don't ripple into UI or UseCases.

---

## 📘 Production UseCase & Mapper Example

```kotlin
// :core:domain (Pure Kotlin, zero Android imports)
interface UserRepository {
    suspend fun getUserProfile(userId: String): Result<UserProfile>
}

class GetUserProfileUseCase @Inject constructor(
    private val repository: UserRepository
) {
    // Main-safe suspend UseCase: delegates I/O cleanly to repository (add withContext(Dispatchers.Default) only for CPU-heavy logic)
    suspend operator fun invoke(userId: String): Result<UserProfile> {
        if (userId.isBlank()) {
            return Result.failure(IllegalArgumentException("Blank userId"))
        }
        return repository.getUserProfile(userId)
    }
}

// :core:data (Implements Domain interface & maps DTOs)
class UserRepositoryImpl @Inject constructor(
    private val api: UserApi,
    private val dao: UserDao
) : UserRepository {
    override suspend fun getUserProfile(userId: String): Result<UserProfile> =
        try {
            val dto = api.fetchUser(userId)
            val entity = dto.toEntity()
            dao.upsert(entity)
            Result.success(entity.toDomain())
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            dao.getUser(userId)?.let { Result.success(it.toDomain()) }
                ?: Result.failure(e)
        }
}
```

---

## 🔄 Comparison: Clean Architecture vs MVVM vs MVP

| Aspect | Clean Architecture | MVVM | MVP |
| :--- | :--- | :--- | :--- |
| **Main Focus** | Strict layer boundaries & Dependency Inversion across `:ui`, `:domain`, `:data` | Presentation separation (`View` $\rightarrow$ `ViewModel` $\rightarrow$ `Model`) | Presentation separation via View/Presenter contracts (legacy XML) |
| **Domain Layer** | Explicit UseCases + pure Kotlin domain models | Optional; small apps talk to Repositories directly | Often omitted or merged into Presenter/Interactor |
| **Framework Coupling** | `:domain` has zero Android dependencies | `ViewModel` uses Jetpack `ViewModel` + Coroutines | Presenter is plain Kotlin/Java with manual attach/detach |
| **Best Fit** | Multi-team / multi-module apps with complex business logic | Standard modern Android apps (Compose + `StateFlow`) | Legacy XML codebases |

> **Pragmatic Note:** Google's App Architecture Guide treats the **Domain layer as optional**—only introduce UseCases when encapsulating complex business logic, combining multiple repositories, or sharing logic across multiple ViewModels (avoid pass-through boilerplate UseCases that just forward a single method call).
