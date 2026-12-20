# 🗡️ Hilt Interview Guide
> **Targeted for Senior Android Developer / Team Lead Roles**
> **Note:** Hilt is Google's recommended DI library for Android, built on top of Dagger with standard Android component lifecycles and KSP support.

![Hilt](https://img.shields.io/badge/Jetpack-Hilt-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Dagger](https://img.shields.io/badge/Powered_By-Dagger-orange?style=for-the-badge)
![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)

---

## 📖 Table of Contents
- [1. Setup & Core Annotations](#1-how-do-you-set-up-hilt-with-ksp)
- [2. Component Hierarchy & Scopes](#3-what-components-and-scopes-are-available-in-hilt)
- [3. Modules, `@EntryPoint` & Scopes](#4-how-do-you-provide-dependencies)
- [4. ViewModels, Compose & `WorkManager`](#8-viewmodel-assistedinject-compose--workmanager)
- [5. Testing with `@TestInstallIn`](#9-testing-with-hilt-testinstallin-vs-uninstallmodules)

---

## ✅ Overview

**Hilt** standardizes Dagger across Android apps by generating predefined components tied to Android lifecycles (`Application`, `Activity`, `Fragment`, `View`, `Service`, `ViewModel`).

---

## 🧩 Interview Questions (Q&A)

### 1. How do you set up Hilt (with KSP)?
1. Apply the Hilt Gradle plugin + **KSP** (`ksp("com.google.dagger:hilt-compiler:...")` or `hilt-android-compiler` instead of deprecated `kapt`).
2. Annotate `Application` with `@HiltAndroidApp`.
3. Annotate Android entry points (`Activity`, `Fragment`, `Service`, `BroadcastReceiver`) with `@AndroidEntryPoint`.

```kotlin
@HiltAndroidApp
class MyApp : Application()

@AndroidEntryPoint
class MainActivity : ComponentActivity()
```

### 2. Main Hilt Annotations
- **`@HiltAndroidApp`:** Generates the root `SingletonComponent` and triggers Hilt codegen.
- **`@AndroidEntryPoint`:** Generates a component injector for an Android framework class (note: Fragments annotated with `@AndroidEntryPoint` must be hosted by an `@AndroidEntryPoint` Activity).
- **`@InstallIn(Component::class)`:** Binds a Dagger `@Module` into a specific Hilt component.
- **`@HiltViewModel`:** Generates `ViewModel` factory bindings automatically.

### 3. What Components and Scopes are available in Hilt?

| Component | Scope Annotation | Lifetime |
| :--- | :--- | :--- |
| `SingletonComponent` | `@Singleton` | Application process |
| `ActivityRetainedComponent` | `@ActivityRetainedScoped` | Survives config changes across Activity recreation |
| `ViewModelComponent` | `@ViewModelScoped` | Single `ViewModel` instance |
| `ActivityComponent` | `@ActivityScoped` | Activity `onCreate` -> `onDestroy` (recreated on rotation) |
| `FragmentComponent` | `@FragmentScoped` | Fragment lifecycle |
| `ViewComponent` / `ViewWithFragmentComponent` | `@ViewScoped` | View lifecycle |
| `ServiceComponent` | `@ServiceScoped` | Service lifecycle |

> **Trap:** `@ActivityRetainedScoped` lives across configuration changes (shared among ViewModels of the same Activity), whereas `@ViewModelScoped` is scoped strictly to one `ViewModel` instance and cleared in `onCleared()`.

### 4. How do you provide dependencies?

```kotlin
@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {
    @Provides
    @Singleton
    fun provideRetrofit(): Retrofit = Retrofit.Builder()
        .baseUrl("https://api.example.com/")
        .build()
}
```

### 5. `@Provides` vs `@Binds` in Hilt
- **`@Provides`:** Used for third-party builders (`Retrofit`, `Room`, `OkHttpClient`) or conditional factory logic.
- **`@Binds`:** Abstract method inside an `abstract class` / `interface` module binding an implementation to an interface without extra factory overhead.

### 6. Predefined Qualifiers (`@ApplicationContext` vs `@ActivityContext`)
Hilt provides `@ApplicationContext` and `@ActivityContext` automatically—always use `@ApplicationContext` in `@Singleton` classes to avoid leaking an `Activity`.

### 7. Injecting Unsupported Classes (`@EntryPoint`)
For classes Hilt cannot constructor/field-inject directly (e.g., `ContentProvider`, custom `AppInitializer`, or non-Hilt libraries), define an `@EntryPoint`:

```kotlin
@EntryPoint
@InstallIn(SingletonComponent::class)
interface AnalyticsEntryPoint {
    fun analyticsService(): AnalyticsService
}

val entryPoint = EntryPointAccessors.fromApplication(context, AnalyticsEntryPoint::class.java)
val service = entryPoint.analyticsService()
```

### 8. `ViewModel`, `@AssistedInject`, Compose & `WorkManager`
- **Compose:** Retrieve a `@HiltViewModel` scoped to the current `NavBackStackEntry` or Activity using **`hiltViewModel()`** (`androidx.hilt:hilt-navigation-compose`).
- **Runtime Arguments (`@AssistedInject` in Hilt 2.49+):** Pass dynamic parameters alongside DI dependencies into a ViewModel via `@HiltViewModel(assistedFactory = DetailViewModel.Factory::class)` and `hiltViewModel<DetailViewModel, DetailViewModel.Factory> { factory -> factory.create(itemId) }`.
- **`WorkManager` (`@HiltWorker`):** Annotate workers with `@HiltWorker` + `@AssistedInject constructor(@Assisted context: Context, @Assisted params: WorkerParameters, private val repo: SyncRepository)`, implement `Configuration.Provider` (`override val workManagerConfiguration: Configuration` with `HiltWorkerFactory`) in `Application`, and **remove the default `WorkManagerInitializer`** (`tools:node="remove"` inside `InitializationProvider` in `AndroidManifest.xml`) so WorkManager uses `HiltWorkerFactory` instead of crashing with `NoSuchMethodException`.

### 9. Testing with Hilt (`@TestInstallIn` vs `@UninstallModules`)
- **`@TestInstallIn(components = [SingletonComponent::class], replaces = [NetworkModule::class])`:** Globally replaces a production module across all test classes (preferred because it avoids re-generating a separate Dagger component per test!).
- **`@UninstallModules` + `@BindValue`:** Replaces modules only for a single test class when per-test overrides are required.

```kotlin
@HiltAndroidTest
class MainTest {
    @get:Rule
    var hiltRule = HiltAndroidRule(this)

    @Inject
    lateinit var repo: Repository
}
```
