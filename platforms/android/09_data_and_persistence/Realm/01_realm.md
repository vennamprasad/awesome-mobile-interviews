# 🔮 Realm Database Interview Guide (Legacy Reference)
> **Legacy Reference — MongoDB Atlas Device Sync & Realm SDKs End-of-Life Notice**
>
> **Important Status Update:** MongoDB deprecated the Realm SDKs (Atlas Device SDKs) and Atlas Device Sync in September 2024, and **officially shut down / reached End-of-Life (EOL) for Atlas Device Sync on September 30, 2025**. Do not adopt MongoDB Realm for new greenfield Android projects; prefer **Room** (or SQLDelight for KMP) and custom/supported sync solutions. This guide is retained for engineers maintaining or migrating legacy Realm codebases.

![Realm](https://img.shields.io/badge/Realm-Legacy_%2F_EOL_Sync-orange?style=for-the-badge&logo=mongodb&logoColor=white)
![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![NoSQL](https://img.shields.io/badge/NoSQL-Database-blue?style=for-the-badge)

---

## 📖 Table of Contents
- [1. Basics & Key Concepts](#1-what-is-realm-database-in-android)
- [2. Operations (Write, Query)](#4-how-do-you-perform-a-write-operation-in-realm)
- [3. Migrations, Threading & Legacy Realm-Java vs Realm-Kotlin](#7-how-do-you-handle-migrations-in-realm)

---

## 🧩 Interview Questions (Q&A)

### 1. What is Realm Database in Android?
**Answer:** Realm is an embedded object database for mobile devices. Historically popular for zero-copy live objects and MongoDB Atlas Device Sync (sunset on September 30, 2025 alongside MongoDB's deprecation of the official Realm SDKs in September 2024), the open-source local repository remains only for legacy maintenance while modern Android projects favor **Room** or **SQLDelight**.

### 2. How does Realm differ from SQLite / Room?
**Answer:** Realm stores native objects directly in a custom storage engine rather than relational SQLite tables, offering lazy-loaded live objects and change notifications without SQL queries—at the cost of a larger native binary footprint, thread-confined instances (in `realm-java`), and migration effort away from deprecated sync services.

### 3. How do you define a Realm model in Android?
**Answer:** In modern **Realm Kotlin SDK** (`io.realm.kotlin`), implement `RealmObject` (unlike legacy `realm-java`, which extended `RealmObject` in Java classes):

```kotlin
// Realm Kotlin SDK
class User : RealmObject {
    @PrimaryKey
    var id: Int = 0
    var name: String = ""
}
```

### 4. How do you perform a write operation in Realm?
**Answer:** All writes must execute inside a write transaction (`realm.write { ... }` in Realm Kotlin, replacing legacy `realm.executeTransaction` callbacks):

```kotlin
// Realm Kotlin SDK
realm.write {
    copyToRealm(User().apply {
        id = 1
        name = "John"
    })
}
```

### 5. How do you query data from Realm?
**Answer:**
```kotlin
// Realm Kotlin SDK
val users = realm.query<User>("name == $0", "John").find()
```

### 6. What are the trade-offs of Realm vs Room?
**Answer:** Realm offers reactive live object graphs and concise object queries, whereas **Room** is first-party AndroidX Jetpack, has built-in KSP compile-time SQL verification, seamless `Flow` / Paging 3 integration, Room KMP support, and long-term Google support.

### 7. How do you handle migrations in Realm?
**Answer:** Increment `schemaVersion` in `RealmConfiguration.Builder` and supply an `AutomaticSchemaMigration` (Realm Kotlin) or `RealmMigration` (legacy `realm-java`) callback to transform added/renamed fields.

### 8. Is Realm thread-safe?
**Answer:** In legacy `realm-java`, `Realm` instances and managed objects are strictly thread-confined—passing a managed `RealmObject` across threads throws `IllegalStateException`. Realm Kotlin SDK (`io.realm.kotlin`) relaxes cross-thread sharing for frozen objects and exposes Kotlin `Flow` via `.asFlow()`.

### 9. How do you close a Realm instance?
**Answer:** Call `realm.close()` when the owning scope shuts down (or manage a singleton `Realm` instance in Realm Kotlin rather than opening/closing per call).

### 10. How does Realm integrate with reactive UI?
**Answer:** Realm Kotlin exposes `query.asFlow()` for Kotlin `StateFlow`/Jetpack Compose; legacy `realm-java` relied on `RealmChangeListener` / RxJava adapters.
