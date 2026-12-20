# 🐘 Gradle Mastery for Android Engineers

> **Target Audience:** Staff Engineers & Build / DevEx Specialists.
> **Scope:** Kotlin DSL, Version Catalogs, Convention Plugins (`build-logic`), AGP 8+ R8 Full Mode, Configuration Cache, and Cacheable Custom Tasks.

![Gradle](https://img.shields.io/badge/Make-Gradle-blue?style=for-the-badge&logo=gradle)

---

## 📖 Table of Contents
- [Level 1: Modern Android Gradle Setup (AGP 8+ & KTS)](#level-1-modern-android-gradle-setup)
- [Level 2: Build Speed, Configuration Cache & KSP](#level-2-build-speed-configuration-cache--ksp)
- [Level 3: Version Catalogs & Dependency Conflicts](#level-3-version-catalogs--dependency-conflicts)
- [Level 4: R8 Full Mode & Resource Shrinking](#level-4-r8-full-mode--resource-shrinking)
- [Level 5: Convention Plugins (`build-logic`), Cacheable Tasks & CI/CD](#level-5-convention-plugins-cacheable-tasks--cicd)

---

## Level 1: Modern Android Gradle Setup

### Q1. KTS (Kotlin DSL) vs Legacy Groovy?
- **Kotlin DSL (`.gradle.kts`):** Statically typed, compile-time checked, IDE autocomplete/refactoring—the default for modern Android projects.
- **Groovy (`.gradle`):** Dynamic, legacy; harder to catch typos or refactor build logic safely.

### Q2. What changed in Android Gradle Plugin (AGP) 8.0+ (and AGP 9.0)?
1. **JDK 17+ Required:** Both AGP 8.x and AGP 9.x require at least **JDK 17** to run Gradle.
2. **`namespace` in `build.gradle.kts`:** Replaces `package="..."` in `AndroidManifest.xml` for `R` / `BuildConfig` code generation.
3. **`nonTransitiveRClass = true` (default):** Each module generates `R` entries only for its *own* resources rather than copying transitive library `R` classes, dramatically shrinking compile/DEX size.
4. **`buildConfig = false` (default):** Enable `buildFeatures { buildConfig = true }` only in modules that actually need generated `BuildConfig` fields.
5. **R8 Full Mode enabled by default** (`android.enableR8.fullMode=true`).
6. **AGP 9.0+ Built-in Kotlin & Gradle 9:** AGP 9.0 requires **Gradle 9.1.0+** and enables Kotlin support natively (removing the need for `org.jetbrains.kotlin.android`; temporary opt-out via `android.builtInKotlin=false`).

---

## Level 2: Build Speed, Configuration Cache & KSP

### Q3. Key `gradle.properties` Flags
```properties
org.gradle.parallel=true
org.gradle.caching=true
org.gradle.configuration-cache=true
# Note: Gradle Daemon is enabled by default since Gradle 3.0
```
*(In large multi-module repos, **Gradle Isolated Projects** allows projects to configure in parallel without mutating each other's models.)*

### Q4. How does the Configuration Cache work?
Gradle serializes the resolved task graph and task inputs after the Configuration phase. On subsequent builds where build scripts and inputs haven't changed, Gradle **skips the entire Configuration phase** and jumps straight to task Execution.
- **Common violation:** Calling `project` at execution time inside `doLast`, reading `System.getenv()` eagerly during configuration time (instead of `providers.environmentVariable(...)`), or using eager `tasks.create` / `project.task(...)` instead of `tasks.register(...)`.

### Q5. How to debug a slow build?
Run `./gradlew assembleDebug --scan` (or `--profile`) to inspect:
1. Configuration vs Execution time.
2. Critical Path (longest serial dependency chain blocking parallel workers).
3. Cache misses (which task inputs changed unexpectedly, e.g., dynamic timestamps in `BuildConfig`).

### Q6. Why migrate from `kapt` to `KSP`?
- **`kapt`:** Generates Java stubs for Kotlin code so Java annotation processors (`javac`) can run—slow and hurts incremental builds.
- **`KSP` (Kotlin Symbol Processing):** Parses Kotlin symbols directly (**up to 2x faster** than `kapt`). Supported by Room, Hilt, Dagger, Moshi, and Koin Annotations—remove the `kapt` plugin once all processors in a module migrate so Java stub generation stops completely.

---

## Level 3: Version Catalogs & Dependency Conflicts

### Q7. How do you structure a Version Catalog (`gradle/libs.versions.toml`)?
Include `[versions]`, `[libraries]`, `[bundles]`, and **`[plugins]`** so plugins and libraries share one source of truth across `:app` and `build-logic`:

```toml
[versions]
agp = "8.7.0"
kotlin = "2.1.0"
retrofit = "2.11.0"

[libraries]
retrofit = { module = "com.squareup.retrofit2:retrofit", version.ref = "retrofit" }
okhttp = { module = "com.squareup.okhttp3:okhttp", version = "4.12.0" }

[bundles]
networking = ["retrofit", "okhttp"]

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
kotlin-android = { id = "org.jetbrains.kotlin.android", version.ref = "kotlin" }
```

### Q8. How to resolve Dependency Conflicts?
- **Use a BOM (Bill of Materials):** e.g., `implementation(platform(libs.androidx.compose.bom))`.
- **`strictly(...)` (replacing deprecated `force = true`):**
```kotlin
implementation("com.example:lib") {
    version { strictly("1.2.0") }
}
```
- **`exclude`:** Exclude conflicting transitive modules cleanly (`exclude(group = "org.json", module = "json")`).

---

## Level 4: R8 Full Mode & Resource Shrinking

### Q9. What is R8 Full Mode (AGP 8+ Default) vs Compatibility Mode?
- **R8** performs code shrinking, obfuscation, optimization, desugaring, and DEX compilation in one pipeline.
- **Full Mode (`android.enableR8.fullMode=true`):** Applies more aggressive optimizations—for example, it does **not** automatically keep default constructors or generic type signatures on classes unless explicitly kept by ProGuard/consumer rules! Reflection-heavy models (Gson) or missing keep rules can break unless using codegen (Kotlinx Serialization / Moshi codegen) or explicit `-keep` rules.

### Q10. Why do we need `proguard-rules.pro` & Resource Shrinking?
- Use `-keep` / `@Keep` to protect reflection/JNI entry points and keep generic signatures where required.
- Enable **`isShrinkResources = true`** alongside **`isMinifyEnabled = true`** to strip unused drawables/layouts (`res/raw/keep.xml` can protect dynamically referenced resources).

---

## Level 5: Convention Plugins, Cacheable Tasks & CI/CD

### Q11. How to write Convention Plugins (`build-logic`) & Cacheable Custom Tasks?
Prefer an included composite build (`includeBuild("build-logic")` in `settings.gradle.kts`) over `buildSrc` so build cache invalidation stays isolated, and annotate custom tasks with **`@CacheableTask`** + lazy **`tasks.register`**:

```kotlin
@CacheableTask
abstract class GenerateManifestNotesTask : DefaultTask() {
    @get:InputDirectory
    @get:PathSensitive(PathSensitivity.RELATIVE)
    abstract val inputDir: DirectoryProperty

    @get:OutputDirectory
    abstract val outputDir: DirectoryProperty

    @TaskAction
    fun generate() {
        // Deterministic work using inputDir & outputDir
    }
}

class AndroidFeatureConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) = with(target) {
        pluginManager.apply("com.android.library")
        tasks.register<GenerateManifestNotesTask>("generateManifestNotes") {
            inputDir.set(layout.projectDirectory.dir("notes"))
            outputDir.set(layout.buildDirectory.dir("generated/notes"))
        }
    }
}
```

### Q12. CI/CD Optimization, Release Signing Secrets & Manifest Merger Conflicts
- **CI Optimization:** Enable remote Gradle Build Cache, cache `~/.gradle/caches` and `~/.gradle/wrapper`, run Lint/Detekt/Unit Tests in parallel jobs, and pass `--no-daemon` only in ephemeral single-invocation containers if memory-constrained.
- **Release Signing & Secret Management:** Never commit `.keystore`/`.jks` files or plaintext passwords. Read signing credentials in `signingConfigs` using Configuration-Cache-safe `providers.environmentVariable(...)` (in CI) or untracked `~/.gradle/gradle.properties` / `keystore.properties` via `providers.gradleProperty(...)`.
- **Manifest Merger Failure:** When two libraries conflict on a manifest attribute (e.g., `android:allowBackup` or `android:exported`), override explicitly in your app's `AndroidManifest.xml` using `tools:replace="android:allowBackup"`.
