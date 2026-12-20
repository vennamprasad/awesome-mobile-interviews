# ⚡ Koin DI & Annotations Interview Guide
> **Targeted for Mid – Senior Android & Kotlin Multiplatform (KMP) Developer Roles**
> **Note:** Koin uses a lightweight Kotlin DSL (Service Locator / DI container) with optional **Koin Annotations + KSP** for compile-time graph checking and **Koin BOM** (`io.insert-koin:koin-bom`).

![Koin](https://img.shields.io/badge/Koin-Framework-orange?style=for-the-badge&logo=kotlin&logoColor=white)
![KMP](https://img.shields.io/badge/Kotlin-Multiplatform-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![Android](https://img.shields.io/badge/Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)

---

## 📖 Table of Contents
- [1. Koin DSL & Constructor DSL](#1-what-are-the-key-koin-dsl-keywords)
- [2. Android & Compose Setup](#2-how-do-you-set-up-koin-in-android--compose)
- [3. Definitions (`single` vs `factory` vs `scoped`)](#4-what-is-the-difference-between-single-vs-factory)
- [4. Koin Annotations & Compile-Time Safety (`KSP`)](#7-koin-annotations-ksp--compile-time-verification)
- [5. Koin vs Hilt](#8-koin-vs-hilt-trade-offs)
- [6. Testing with `KoinTestRule` & `verify()`](#9-testing-with-koin-kointestrule--verify)

---

## ✅ Overview

**Koin** is a pragmatic Kotlin-first DI framework popular in **Kotlin Multiplatform (KMP)** and Android apps.
- **How Standard Koin DSL Works Under the Hood:** Standard Koin DSL does **not** scan packages with runtime reflection; it uses Kotlin **`inline reified`** functions and constructor/lambda factories stored in an internal map by `KClass` + qualifier.
- **Optional Compile-Time Codegen:** Koin Annotations (`@Single`, `@Factory`, `@KoinViewModel`) use **`koin-ksp-compiler`** with `KOIN_CONFIG_CHECK=true` for Dagger-like compile-time safety when desired.

---

## 🧩 Interview Questions (Q&A)

### 1. What are the key Koin DSL keywords?
- **`module { }`:** Container declaring bindings.
- **`single { }` / `singleOf(::Impl)`:** Singleton cached for the Koin container lifetime.
- **`factory { }` / `factoryOf(::Impl)`:** Creates a new instance on every resolution.
- **`viewModel { }` / `viewModelOf(::MyViewModel)`:** Android `ViewModel` lifecycle binding.
- **`get()`:** Resolves a dependency inside a manual lambda definition (constructor DSL `singleOf`/`viewModelOf` wires constructor params automatically).

### 2. How do you set up Koin in Android & Compose?
Start Koin once in `Application.onCreate()` (using `koin-bom` to align versions):

```kotlin
val appModule = module {
    singleOf(::UserRepositoryImpl) bind UserRepository::class
    viewModelOf(::MainViewModel)
}

class MyApp : Application() {
    override fun onCreate() {
        super.onCreate()
        startKoin {
            androidLogger()
            androidContext(this@MyApp)
            modules(appModule)
        }
    }
}
```

In **Jetpack Compose** (`koin-androidx-compose`):
```kotlin
@Composable
fun MainScreen(
    viewModel: MainViewModel = koinViewModel(),
    analytics: Analytics = koinInject()
) {
    // ...
}
```

### 3. How do you inject in an Activity / Fragment?

```kotlin
class MainActivity : AppCompatActivity() {
    private val viewModel: MainViewModel by viewModel()
    private val repository: UserRepository by inject()
}
```

### 4. What is the difference between `single` vs `factory`?
- **`single`:** Cached singleton instance reused across resolutions.
- **`factory`:** Fresh instance created every time it is requested.

### 5. How to pass runtime parameters (`parametersOf`)?

```kotlin
val featureModule = module {
    factory { (id: String) -> UserPresenter(id) }
}

// Inside an Activity, Fragment, or KoinComponent:
val presenter: UserPresenter by inject { parametersOf("user_123") }
```

### 6. Scopes in Koin
Ties dependency lifetimes to a specific Activity, Fragment, or custom session scope (implement **`AndroidScopeComponent`** with `override val scope: Scope by activityScope()`—or extend `ScopeActivity()`—so `by inject()` resolves from `MyActivity`'s scope and closes on destroy; close custom non-lifecycle scopes manually):

```kotlin
val sessionModule = module {
    scope<MyActivity> {
        scoped { SessionManager() }
    }
}

class MyActivity : AppCompatActivity(), AndroidScopeComponent {
    override val scope: Scope by activityScope()
    private val sessionManager: SessionManager by inject()
}
```

### 7. Koin Annotations (`KSP`) & Compile-Time Verification
With **`koin-annotations`** + **`koin-ksp-compiler`**:
- Annotate classes with `@Single`, `@Factory`, `@KoinViewModel`, and `@Module` / `@ComponentScan`.
- Setting `ksp { arg("KOIN_CONFIG_CHECK", "true") }` validates missing bindings at **compile time** rather than waiting for runtime!

### 8. Koin vs Hilt (Trade-offs)

| Dimension | Koin | Hilt |
| :--- | :--- | :--- |
| **Mechanism** | Kotlin DSL (`inline reified` lambdas) + optional KSP Annotations | Compile-time Dagger code generation (KSP / `kapt`) |
| **KMP Support** | First-class (`commonMain`, Android, iOS, Desktop) | Android-only (use Koin or `kotlin-inject` for KMP) |
| **Safety** | Runtime by default; compile-time via `verify()` tests or `KOIN_CONFIG_CHECK` | Compile-time errors by default |
| **Build Overhead** | Minimal (zero annotation processing in DSL mode) | Moderate (Dagger graph generation) |

### 9. Testing with Koin (`KoinTestRule` & `verify()`)
Never call `startKoin` / `stopKoin` without `try/finally` or a JUnit rule—a failed assertion leaks the global Koin container into subsequent tests!

```kotlin
class AppModuleTest : KoinTest {

    @get:Rule
    val koinTestRule = KoinTestRule.create {
        modules(testModule)
    }

    @Test
    fun verifyDependencyGraph() {
        // Verifies all constructor dependencies without instantiating Android objects
        appModule.verify(extraTypes = listOf(Context::class))
    }

    @Test
    fun resolvesRepository() {
        val repo: UserRepository by inject()
        assertNotNull(repo)
    }
}
```
