# 🔐 Jetpack DataStore & Preferences Persistence Guide
> **Targeted for Mid – Senior Android Developer Roles**
> **Note:** Jetpack DataStore is the modern replacement for `SharedPreferences` and deprecated `EncryptedSharedPreferences`.

![DataStore](https://img.shields.io/badge/Android-DataStore-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Kotlin](https://img.shields.io/badge/Kotlin-Flow_%26_Coroutines-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)

---

## 📖 Table of Contents
- [1. Why DataStore Replaced `SharedPreferences`](#1-why-datastore-replaced-sharedpreferences)
- [2. Preferences DataStore vs Proto DataStore](#2-preferences-datastore-vs-proto-datastore)
- [3. Migrating from `SharedPreferences` Safely](#3-migrating-from-sharedpreferences-safely)
- [4. Encrypting Sensitive Data (`EncryptedSharedPreferences` Deprecation -> Tink + DataStore)](#4-encrypting-sensitive-data-encryptedsharedpreferences-deprecation---tink--datastore)
- [5. Common Production Pitfalls](#5-common-production-pitfalls)

---

## 1. Why `DataStore` Replaced `SharedPreferences`

| Feature | `SharedPreferences` (Legacy) | Jetpack `DataStore` (Modern) |
| :--- | :--- | :--- |
| **Main-Thread Safety** | Synchronous `get*` / `commit()` block UI thread; `apply()` can still block on `fsync()` during `onPause`/`onStop` (ANR risk) | Asynchronous via Coroutines & `Flow`; disk I/O runs on `Dispatchers.IO` |
| **Error Signaling** | Throws runtime `ClassCastException` or silently ignores parse errors | Exposes `IOException` cleanly through `Flow.catch` |
| **Transactional Atomicity** | Weak cross-field guarantees | Transactional `edit { ... }` / `updateData { ... }` |
| **Type Safety** | String keys only | **Proto DataStore** provides compile-time schema & type safety |

---

## 2. Preferences DataStore vs Proto DataStore

### Preferences DataStore (Key–Value)
Best for simple settings (theme mode, onboarding flags, feature toggles):

```kotlin
private val Context.settingsDataStore: DataStore<Preferences> by preferencesDataStore(
    name = "settings",
    corruptionHandler = ReplaceFileCorruptionHandler { emptyPreferences() }
)

class SettingsRepository(private val dataStore: DataStore<Preferences>) {
    private object Keys {
        val DARK_MODE = booleanPreferencesKey("dark_mode")
    }

    val isDarkMode: Flow<Boolean> = dataStore.data
        .catch { exception ->
            if (exception is IOException) emit(emptyPreferences()) else throw exception
        }
        .map { prefs -> prefs[Keys.DARK_MODE] ?: false }

    suspend fun setDarkMode(enabled: Boolean) {
        dataStore.edit { prefs ->
            prefs[Keys.DARK_MODE] = enabled
        }
    }
}
```

### Proto / Typed DataStore (Schema-Safe)
Uses Protocol Buffers or Kotlinx Serialization with a custom `Serializer<T>` (`defaultValue`, `readFrom`, `writeTo`) for strongly typed structured settings without string keys:

```kotlin
@Serializable
data class UserSettings(val darkMode: Boolean = false, val onboardingComplete: Boolean = false)

object UserSettingsSerializer : Serializer<UserSettings> {
    override val defaultValue = UserSettings()

    override suspend fun readFrom(input: InputStream): UserSettings = try {
        Json.decodeFromString(input.readBytes().decodeToString())
    } catch (e: SerializationException) {
        throw CorruptionException("Cannot read UserSettings", e)
    }

    override suspend fun writeTo(t: UserSettings, output: OutputStream) =
        output.write(Json.encodeToString(t).encodeToByteArray())
}

private val Context.userSettingsStore: DataStore<UserSettings> by dataStore(
    fileName = "user_settings.json",
    serializer = UserSettingsSerializer,
    corruptionHandler = ReplaceFileCorruptionHandler { UserSettings() }
)
```

---

## 3. Migrating from `SharedPreferences` Safely

Pass `SharedPreferencesMigration(context, "legacy_user_prefs")` to `produceMigrations` when building DataStore. On first read, DataStore copies all migrated keys atomically and clears the legacy XML file automatically:

```kotlin
private val Context.userPrefsDataStore: DataStore<Preferences> by preferencesDataStore(
    name = "user_prefs",
    produceMigrations = { context ->
        listOf(SharedPreferencesMigration(context, "legacy_user_prefs"))
    }
)
```

---

## 4. Encrypting Sensitive Data (`EncryptedSharedPreferences` Deprecation -> Tink + DataStore)

> [!IMPORTANT]
> **`EncryptedSharedPreferences` Deprecation:** `androidx.security:security-crypto` (`EncryptedSharedPreferences` and `EncryptedFile`) has been **deprecated** due to synchronous `SharedPreferences` blocking, maintenance overhead, and OEM Keystore keyset corruption issues.

**Modern Replacement:** Pair **Proto/Typed DataStore** with **Google Tink (`Aead` / `StreamingAead` backed by Android Keystore)** inside a custom DataStore `Serializer<T>`:
- Encrypt the entire serialized payload inside `writeTo(t, output)` and decrypt inside `readFrom(input)`.
- Keep DataStore off the main thread automatically while storing encrypted tokens/secrets safely on disk.

---

## 5. Common Production Pitfalls

1. **Multiple `DataStore` instances for the same file (or across processes):** Creating more than one `DataStore` pointing to the same filename in the same process throws `IllegalStateException`. Always provide `DataStore` as a **singleton** (via Hilt `@Singleton` or top-level `by preferencesDataStore(...)` / `by dataStore(...)`). If widgets or background services run in separate OS processes and share a file, use **`MultiProcessDataStoreFactory.create(...)`** (`androidx.datastore:datastore:1.1+`) rather than single-process `DataStore`.
2. **Omitting `ReplaceFileCorruptionHandler` on corrupted files:** Catching `IOException` inside `dataStore.data.catch { ... }` prevents read crashes, but without `corruptionHandler = ReplaceFileCorruptionHandler { ... }` the corrupted file stays on disk and subsequent `edit {}` / `updateData {}` writes will keep throwing `CorruptionException`.
3. **Blocking the main thread with `runBlocking { dataStore.data.first() }`:** Re-introduces the ANRs DataStore was designed to eliminate! Collect asynchronously via `Flow` or load in `ViewModel`.
4. **Using DataStore for large datasets:** DataStore loads the entire file into memory and rewrites it on update. Use **Room** for relational, large, or queryable data.
