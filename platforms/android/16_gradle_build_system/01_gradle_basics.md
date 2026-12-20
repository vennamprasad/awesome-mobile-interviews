# 🐘 Gradle Basics Interview Guide
> **Targeted for Mid – Senior Android Developer Roles**
> **Note:** Covers Gradle fundamentals (with Kotlin DSL `.kts` preferred over legacy Groovy). For Staff-level R8 Full Mode, Version Catalogs, Configuration Cache, and Convention Plugins, see [02. Gradle Mastery](./02_gradle_mastery.md).

![Gradle](https://img.shields.io/badge/Build_Tool-Gradle-02303A?style=for-the-badge&logo=gradle&logoColor=white)
![Kotlin](https://img.shields.io/badge/DSL-Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![Groovy](https://img.shields.io/badge/Legacy-Groovy-4298B8?style=for-the-badge&logo=apachegroovy&logoColor=white)

---

## 📖 Table of Contents
- [1. Gradle Wrapper & Build Phases](#1-what-is-the-gradle-wrapper-gradlew)
- [2. Dependencies (`implementation` vs `api`)](#2-implementation-vs-api)
- [3. Build Types, Flavors & Variants](#3-build-types-vs-product-flavors)
- [4. Build Speed & `buildSrc` vs `build-logic`](#6-optimizing-build-speed)
- [5. Lazy Tasks & Dependency Resolution](#8-lazy-custom-task-example-tasksregister)
- [6. R8 Shrinking & Obfuscation](#10-r8-shrinking-optimization--obfuscation)

---

## ✅ Overview

**Gradle** is the official build automation system for Android. Modern Android projects use **Kotlin DSL (`build.gradle.kts`, `settings.gradle.kts`)** for compile-time type safety and IDE autocomplete, replacing legacy Groovy (`build.gradle`).

---

## 🧩 Interview Questions (Q&A)

### 1. What is the Gradle Wrapper (`gradlew`)?
A wrapper script and properties file (`gradle/wrapper/gradle-wrapper.properties`) that downloads and executes a pinned Gradle distribution, ensuring every developer and CI runner builds with the exact same Gradle version.

### 2. `implementation` vs `api`?
- **`implementation` (Default):** Dependency is internal to the module—changes inside it do *not* recompile downstream consumer modules' ABI/compile classpaths. **Faster builds.**
- **`api`:** Dependency is exposed transitively on the module's public ABI. Changing it forces recompilation of all downstream modules. Use only when a dependency's types appear in your module's public API.

### 3. Build Types vs Product Flavors?
- **Build Types:** Technical build configurations (`debug`, `release`, `benchmark`) controlling minification, debuggability, and signing.
- **Product Flavors:** Product/environment variants (`free`, `paid`, `staging`, `prod`) controlling applicationId suffixes, resources, and source sets.
- **Build Variant** = `ProductFlavor` + `BuildType` (e.g., `freeRelease`).

### 4. What is `settings.gradle.kts`?
Executed during the **Initialization Phase**. Declares included subprojects (`include(":app", ":core:network")`), composite builds (`includeBuild("build-logic")`), plugin repositories (`pluginManagement`), and centralized dependency repositories (`dependencyResolutionManagement`).

### 5. Gradle Build Phases Lifecycle
1. **Initialization:** Determines which projects/modules participate in the build.
2. **Configuration:** Evaluates build scripts and constructs the task graph. *(Avoid heavy I/O or eager task creation here—Configuration Cache skips this phase when build logic inputs haven't changed!)*
3. **Execution:** Executes only the requested tasks and their dependencies.

### 6. Optimizing Build Speed
1. **Parallel Execution & Build Cache:** `org.gradle.parallel=true`, `org.gradle.caching=true` (Daemon is enabled by default since Gradle 3.0).
2. **Configuration Cache:** `org.gradle.configuration-cache=true` (avoid legacy `org.gradle.configureondemand=true`, which is discouraged and incompatible with modern Configuration Cache workflows).
3. **Avoid Dynamic Versions:** Never use `1.0.+`—it breaks reproducibility and forces periodic network metadata checks.
4. **Use KSP instead of `kapt`:** Kotlin Symbol Processing avoids generating Java stubs (remove the `kapt` plugin completely once all processors in a module migrate).

### 7. `buildSrc` vs `build-logic` (Composite Builds)
- **`buildSrc`:** Special root directory compiled onto the classpath of every subproject. **Drawback:** Any change inside `buildSrc` invalidates the build cache across *all* modules in the project.
- **`build-logic` (`includeBuild("build-logic")`):** Preferred in multi-module apps because convention plugins are built as an isolated composite build, keeping cache invalidation scoped and playing nicely with Configuration Cache.

### 8. Lazy Custom Task Example (`tasks.register`)
Always register tasks lazily via `tasks.register(...)` instead of eager `task ...` / `tasks.create(...)` so tasks aren't configured unless actually executed:

```kotlin
tasks.register<Copy>("copyDocs") {
    from(layout.projectDirectory.dir("src/main/doc"))
    into(layout.buildDirectory.dir("target/doc"))
}
```

### 9. Dependency Version Conflicts
Use **Version Catalogs** (`libs.versions.toml`) + **BOMs** (Compose BOM, Firebase BOM) first. For targeted conflict overrides in Kotlin DSL, prefer `constraints` or `strictly(...)` rather than global eager `configurations.all { ... }`:

```kotlin
dependencies {
    implementation("com.google.code.gson:gson") {
        version { strictly("2.11.0") }
    }
}
```

### 10. R8 Shrinking, Optimization & Obfuscation
**R8** (replacing legacy ProGuard) combines shrinking, optimization, obfuscation, desugaring, and DEX compilation in one pass:
1. **Tree Shaking (Shrinking):** Strips unreachable classes, methods, and unused resources (`isShrinkResources = true`).
2. **Obfuscation:** Renames classes/members to short identifiers (paired with mapping files uploaded to Play Console for deobfuscating stack traces).
3. **Optimization:** Inlines methods, removes dead branches, and merges classes.
