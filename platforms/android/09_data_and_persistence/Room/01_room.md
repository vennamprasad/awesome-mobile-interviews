# 🗄️ Room Database Interview Guide

> **Targeted for Senior Android Developer / Team Lead Roles**
> **Note:** A robust persistence library over SQLite.

![Room](https://img.shields.io/badge/Android-Room-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![Jetpack](https://img.shields.io/badge/Jetpack-Architecture-orange?style=for-the-badge)

---

## 📖 Table of Contents

- [1. Basics & Key Concepts](#1-what-is-room-in-android)
- [2. Components (Entity, DAO, KSP)](#2-what-are-the-main-components-of-room)
- [3. Advanced Operations & Migrations](#6-how-does-room-handle-database-migrations)
- [4. Security (`sqlcipher-android`) & Optimization](#12-how-can-you-secure-data-stored-in-room)

---

## 🟢 Basic Questions

### 1. What is Room in Android?

Room is a persistence library that provides an abstraction layer over SQLite to allow fluent database access while harnessing the full power of SQLite.

### 2. What are the main components of Room?

- **Entity:** Represents a table within the database.
- **DAO (Data Access Object):** Contains methods for accessing the database.
- **Database:** The main access point to the persisted data.

### 3. How do you define an Entity in Room?

An Entity is defined using the `@Entity` annotation on a data class. Each property represents a column.

```kotlin
@Entity
data class User(
    @PrimaryKey val uid: Int,
    @ColumnInfo(name = "name") val name: String?
)
```

### 4. What is a DAO in Room (and KSP vs `kapt`)?

DAO is an interface annotated with `@Dao` that defines compile-time verified database operations (`@Insert`, `@Upsert` [Room 2.5+], `@Delete`, `@Update`, `@Query`).
- **Build Setup:** Prefer **KSP** (`ksp("androidx.room:room-compiler:...")`) over deprecated `kapt` for faster Kotlin incremental builds, and configure the **`androidx.room` Gradle plugin** (`room { schemaDirectory("$projectDir/schemas") }`) so schema JSON files are exported for migrations and tests.

### 5. How do you create a Room Database?

Extend `RoomDatabase` and annotate with `@Database`. Include entities and DAOs.

```kotlin
@Database(entities = [User::class], version = 1)
abstract class AppDatabase : RoomDatabase() {
    abstract fun userDao(): UserDao
}
```

---

## 🟠 Advanced Questions

### 6. How does Room handle database migrations?

Room uses the `Migration` class to define migration paths between versions. You register migrations when building the database.

### 7. What is the purpose of `@Query` annotation?

`@Query` is used to define custom SQL queries for fetching, updating, or deleting data.

### 8. How does Room support LiveData and Flow?

Room can return `LiveData` or `Flow` from DAO queries, enabling reactive data updates in the UI.

### 9. What is the difference between `@Embedded` and `@Relation`?

- `@Embedded` flattens fields from another object as columns in the same table.
- `@Relation` models one-to-many or many-to-many relationships across tables. Always annotate `@Relation` DAO queries with **`@Transaction`** so Room runs the parent and child queries atomically against a consistent snapshot.

### 10. How do you test Room databases?

Use in-memory databases (`Room.inMemoryDatabaseBuilder`) for unit testing, and use `@Test` annotations to verify DAO operations.

### 11. How do you integrate Room with Dependency Injection (DI)?

Room databases and DAOs can be provided as dependencies using DI frameworks like Dagger or Hilt. Annotate your `AppDatabase` provider with `@Singleton` and inject DAOs where needed.

```kotlin
@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {
    @Provides
    @Singleton
    fun provideDatabase(@ApplicationContext context: Context): AppDatabase =
        Room.databaseBuilder(context, AppDatabase::class.java, "app_db").build()

    @Provides
    fun provideUserDao(db: AppDatabase): UserDao = db.userDao()
}
```

### 12. How can you secure data stored in Room?

- Use **SQLCipher** to encrypt the SQLite database.
- Restrict access to the database file using proper file permissions.
- Avoid storing sensitive data in plain text.
- Use ProGuard or R8 to obfuscate code and prevent reverse engineering.

### 13. How do you use `sqlcipher-android` with Room for encryption?

> **Migration Notice:** `net.zetetic:android-database-sqlcipher` (`SupportFactory`) is deprecated/EOL. Modern apps must use **`net.zetetic:sqlcipher-android`** (`SupportOpenHelperFactory`, which also supports 16 KB memory page sizes required by Google Play).

Load the native library and supply a key retrieved or unwrapped from **Android Keystore** (never hardcode passphrases in source code!):

```kotlin
System.loadLibrary("sqlcipher")

val passphrase: ByteArray = keystoreManager.getOrGenerateDbPassphrase()
val factory = SupportOpenHelperFactory(passphrase)

Room.databaseBuilder(context, AppDatabase::class.java, "secure-db")
    .openHelperFactory(factory)
    .build()
```

### 14. What are best practices for securing Room database access?

- Use DI to manage database instances and avoid memory leaks.
- Encrypt sensitive data before storing.
- Validate user input to prevent SQL injection (even though Room uses parameterized queries).
- Regularly update dependencies to patch security vulnerabilities.

### 15. How do you handle large data sets efficiently in Room?

- Use **Paging 3** (`PagingSource` + `RemoteMediator`) to stream data in windows.
- Write optimized SQL queries with proper indexes and **keyset pagination** (`WHERE id < :lastId ORDER BY id DESC LIMIT :limit`), avoiding large `OFFSET` scans which degrade linearly.

### 16. How do you perform multi-threaded operations & Room KMP?

- Room supports `suspend` functions, Kotlin `Flow` observables (re-emitting whenever observed tables change), and `withTransaction { ... }` for multi-step coroutine transactions.
- Room uses **WAL (Write-Ahead Logging)** mode by default on modern Android, allowing concurrent reads alongside writes.
- **Room 2.7+ Kotlin Multiplatform (KMP):** Room supports Android, iOS, and Desktop targets via `BundledSQLiteDriver` (`.setDriver(BundledSQLiteDriver())`) and `SQLiteConnection` migrations alongside KSP.

### 17. How do you handle complex relationships (many-to-many) in Room?

- Create a junction (cross-reference) entity to represent the relationship.
- Use `@Relation` annotations in data classes to fetch related data.

### 18. What strategies do you use for versioning and migration in production apps?

- Plan migrations ahead and test thoroughly.
- Use fallback strategies like `fallbackToDestructiveMigration(dropAllTables = true)` *(the zero-arg overload was deprecated in Room 2.7.0+)* only for non-critical cache/local data.
- Maintain migration scripts and automate migration testing.

### 19. How do you optimize Room queries for performance?

- Use projections to fetch only required columns.
- Add indexes to frequently queried columns.
- Profile queries using Android Studio’s Database Inspector.

### 20. How do you handle schema changes without data loss?

- Write custom migration logic to transform and preserve data.
- Backup data before applying migrations in critical applications.
- Use temporary tables if needed during migration steps.

### 21. Can you show basic migration logic in Room with an example?

To migrate a Room database from one version to another, implement a `Migration` object specifying the start and end versions and the SQL statements needed to update the schema.

```kotlin
val MIGRATION_1_2 = object : Migration(1, 2) {
    override fun migrate(database: SupportSQLiteDatabase) {
        // Example: Add a new column to the User table
        database.execSQL("ALTER TABLE User ADD COLUMN age INTEGER DEFAULT 0 NOT NULL")
    }
}

// Register migration when building the database
Room.databaseBuilder(context, AppDatabase::class.java, "app_db")
    .addMigrations(MIGRATION_1_2)
    .build()
```

### 22. What are `TypeConverters` in Room and when should you use them?

Room can only store primitive data types (like `Int`, `String`, etc.). If you want to store custom objects (like `Date`, `UUID`, or a list of items), you must use `@TypeConverter`. They convert your custom object into a primitive type that SQLite can understand, and vice versa.

```kotlin
class Converters {
    @TypeConverter
    fun fromTimestamp(value: Long?): Date? = value?.let { Date(it) }

    @TypeConverter
    fun dateToTimestamp(date: Date?): Long? = date?.time
}

// Attach it to the database
@Database(entities = [User::class], version = 1)
@TypeConverters(Converters::class)
abstract class AppDatabase : RoomDatabase() { ... }
```

### 23. How do you implement Partial Database Updates in Room?

You can use `@Update(entity = User::class)` with a partial data class (POJO) containing only the primary key and the specific fields you want to update (note: pass the target `@Entity` table class in the annotation, not a second `@Entity`). Alternatively, you can write a targeted `@Query`.

Using a targeted `@Query` is usually the cleanest for single-field updates:

```kotlin
@Query("UPDATE User SET age = :newAge WHERE uid = :userId")
suspend fun updateUserAge(userId: Int, newAge: Int)
```

### 24. Explain Full-Text Search (FTS) in Room. How do you enable it?

SQLite has a powerful extension for text searches, called FTS (Full-Text Search). Room supports this via the `@Fts3` or `@Fts4` annotations. An FTS table uses a special underlying structure that drastically speeds up `MATCH` queries instead of using slow `LIKE '%query%'` queries.

```kotlin
@Fts4
@Entity(tableName = "documents")
data class Document(
    @PrimaryKey @ColumnInfo(name = "rowid") val rowId: Int, // FTS requires rowid
    val title: String,
    val body: String
)

// In DAO
@Query("SELECT * FROM documents WHERE documents MATCH :query")
suspend fun searchDocuments(query: String): List<Document>
```

### 25. What is `autoMigrations` and how does it simplify schema updates?

Starting in Room 2.4.0, you can configure `autoMigrations` on `@Database` (requires **`exportSchema = true`** so Room has both `from` and `to` schema JSON snapshots!) to auto-generate migrations for simple schema additions. For column/table renames or deletions, supply an `AutoMigrationSpec` (`@RenameColumn`, `@DeleteColumn`, `@RenameTable`, `@DeleteTable`):

```kotlin
@Database(
    version = 2,
    entities = [User::class],
    exportSchema = true,
    autoMigrations = [
        AutoMigration(from = 1, to = 2, spec = AppDatabase.Migration1To2Spec::class)
    ]
)
abstract class AppDatabase : RoomDatabase() {
    @RenameColumn(tableName = "User", fromColumnName = "name", toColumnName = "full_name")
    class Migration1To2Spec : AutoMigrationSpec
}
```

Use manual `Migration(from, to)` objects for complex data transformations or table splits.
