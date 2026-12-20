# 🗡️ Dagger 2 Interview Guide
> **Targeted for Senior Android Developer / Team Lead Roles**
> **Note:** Dagger 2 is a compile-time DI framework; **Hilt** (built on Dagger) is recommended for most Android apps, while pure Dagger 2 remains common in custom multi-module or library graphs.

![Dagger](https://img.shields.io/badge/Google-Dagger_2-orange?style=for-the-badge&logo=google&logoColor=white)
![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![DI](https://img.shields.io/badge/Pattern-Dependency_Injection-blue?style=for-the-badge)

---

## 📖 Table of Contents
- [1. Core Concepts & Components](#1-what-is-dependency-injection-di)
- [2. Modules, `@Provides` & `@Binds`](#3-how-do-you-define-a-module)
- [3. Component Creation, Subcomponents & Scopes](#5-subcomponents-component-dependencies--componentfactory)
- [4. Injection, Qualifiers & Multibindings](#7-constructor-injection-vs-field-injection)
- [5. Circular Dependencies & KSP](#10-circular-dependencies--ksp-support)

---

## ✅ Overview

**Dagger 2** is a static, compile-time dependency injection framework for Java and Kotlin. It generates factory and component wiring code during compilation (**KSP** support arrived initially in alpha in Dagger 2.48 and matured to stable in modern Dagger 2.x to replace slower `kapt` annotation processing).

**Key Benefits:**
- **Compile-time graph validation:** Missing bindings or cycles fail the build rather than crashing at runtime.
- **No runtime reflection:** Fast startup and R8-friendly generated code.

---

## 🧩 Interview Questions (Q&A)

### 1. What is Dependency Injection (DI)?
DI is a pattern where a class receives its collaborators from an external injector rather than instantiating them directly, enabling loose coupling, testability with fakes, and centralized lifecycle scoping.

### 2. Dagger Components Breakdown
- **`@Component`:** Interface that generates the dependency graph and exposes entry points / `inject(target)` methods.
- **`@Module`:** Class/object providing bindings (`@Provides`, `@Binds`).
- **`@Inject`:** Marks a constructor for Dagger to instantiate or a field/method for member injection.

### 3. How do you define a Module?

```kotlin
@Module
object NetworkModule {
    @Provides
    @Singleton
    fun provideApiService(retrofit: Retrofit): ApiService =
        retrofit.create(ApiService::class.java)
}
```

### 4. What is the difference between `@Provides` vs `@Binds`?
- **`@Provides`:** Concrete factory function when you instantiate third-party classes (Builders) or run setup logic.
- **`@Binds`:** Abstract method mapping an implementation to an interface. Generates less boilerplate (no factory class for the method itself) and requires an `abstract class` or `interface` module.

```kotlin
@Module
abstract class RepositoryModule {
    @Binds
    abstract fun bindRepo(repoImpl: UserRepositoryImpl): UserRepository
}
```

### 5. Subcomponents, Component Dependencies & `@Component.Factory`
- **Subcomponent (`@Subcomponent`):** Child graph that inherits parent bindings and adds a narrower scope (e.g., `UserComponent` inside `AppComponent`).
- **Component Dependencies (`dependencies = [...]`):** Decoupled components (used in multi-module/dynamic feature graphs) where the dependent component only sees bindings explicitly exposed by the dependency interface.
- **`@Component.Factory` vs `@Component.Builder`:** Prefer **`@Component.Factory`** (`fun create(@BindsInstance app: Application): AppComponent`)—it enforces all required inputs at compile time in a single method rather than risking missing setter calls on a Builder.

### 6. Explain Scopes (`@Singleton`, `@Reusable`, Custom Scopes)
- **`@Singleton` / Custom `@Scope` (`@ActivityScope`):** Caches one instance per component instance (synchronized double-checked locking).
- **`@Reusable`:** Hints that Dagger *may* reuse an existing instance when convenient without strictly guaranteeing a single instance across threads/subcomponents (lower synchronization overhead than `@Singleton`).

```kotlin
@Scope
@Retention(AnnotationRetention.RUNTIME)
annotation class ActivityScope
```

### 7. Constructor Injection vs Field Injection
- **Constructor Injection (Preferred):** Works in plain classes, keeps dependencies immutable (`val`), and requires no framework hooks (`class Repo @Inject constructor(private val api: Api)`).
- **Field Injection:** Needed when the OS instantiates the object (`Activity`, `Fragment`, `Service`).

### 8. How to handle Multiple Implementations (`@Qualifier` / `@Named`)?

```kotlin
@Qualifier
@Retention(AnnotationRetention.BINARY)
annotation class AuthClient

@Module
object ClientModule {
    @Provides
    @AuthClient
    fun provideAuthRetrofit(): Retrofit = ...
}
```

### 9. What is Multibinding?
Collects bindings from across modules into a `Set<T>` (`@IntoSet`, `@ElementsIntoSet`) or `Map<K, V>` (`@IntoMap` with `@StringKey`, `@ClassKey`, etc.)—useful for app startup initializers, interceptors, or plugin registries.

### 10. Circular Dependencies & KSP Support
- **Breaking cycles (`A <-> B`):** Refactor shared responsibility into a third class `C`, or inject **`Provider<B>`** / **`dagger.Lazy<B>`** (defers instantiation until `.get()`).
- **`Lazy<T>` vs `Provider<T>`:** `Lazy<T>` computes once on first `.get()` and caches the result; `Provider<T>` asks the graph for an instance on every `.get()` call (returning a new instance unless scoped).
- **KSP:** Enable `ksp("com.google.dagger:dagger-compiler:...")` instead of `kapt` for faster Kotlin incremental builds.
