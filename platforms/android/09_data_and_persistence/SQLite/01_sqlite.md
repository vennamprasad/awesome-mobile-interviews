# 🗃️ SQLite Interview Questions
> **Targeted for Mid – Senior Android Developer Roles**
> **Note:** Raw `SQLiteOpenHelper` is rarely used directly in modern Android (prefer **Room**), but understanding SQLite internals, WAL concurrency, and query plans is essential for Senior interviews and database debugging.

![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)
![Android](https://img.shields.io/badge/Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Database](https://img.shields.io/badge/Database-SQL-blue?style=for-the-badge)

---

## 📖 Table of Contents
- [1. Basics & Key Concepts](#-basic-questions)
- [2. Advanced Operations & Transactions](#-advanced-questions)
- [3. WAL Concurrency & Query Optimization](#18-what-is-write-ahead-logging-wal-in-sqlite)

---

## 🟢 Basic Questions

### 1. What is SQLite?
SQLite is an embedded, serverless, ACID-compliant C-language SQL database engine stored in a single cross-platform file on device storage.

### 2. What are the storage classes in SQLite?
SQLite uses dynamic typing with five storage classes: **`NULL`**, **`INTEGER`** (signed 1–8 byte int), **`REAL`** (64-bit IEEE float), **`TEXT`**, and **`BLOB`**.

### 3. How do you access SQLite in Android?
Via **`SQLiteOpenHelper`** (or AndroidX `SupportSQLiteOpenHelper` / Room), overriding `onCreate()` and `onUpgrade()`.

### 4. What is the role of `SQLiteOpenHelper`?
Manages opening, creating, and versioning the database file via `getReadableDatabase()` and `getWritableDatabase()` (note: both may return the same writable handle unless disk is full/read-only).

### 5. How do you insert data into SQLite?
Use `insert()` / `insertOrThrow()` with `ContentValues`, or compiled `SQLiteStatement` bindings for high-throughput batches.

### 6. How do you query data from SQLite?
Use `query()` (structured) or `rawQuery(sql, selectionArgs)` (raw SQL with `?` bindings).

### 7. What is a `Cursor` in Android SQLite?
A `Cursor` provides row-by-row access to a query result set. Always close `Cursor`s (e.g., via Kotlin `.use { }`) to prevent native memory/file-descriptor leaks.

### 8. How do you update data in SQLite?
Use `update(table, values, whereClause, whereArgs)`.

### 9. How do you delete data in SQLite?
Use `delete(table, whereClause, whereArgs)`.

### 10. What is a `ContentProvider` in relation to SQLite?
A `ContentProvider` exposes structured data (often backed by SQLite) across process boundaries via `content://` URIs and permissions.

---

## 🟠 Advanced Questions

### 11. How do you handle database upgrades in `SQLiteOpenHelper`?
Override `onUpgrade(db, oldVersion, newVersion)` and run sequential incremental `ALTER TABLE` / table-rebuild migrations inside a transaction.

### 12. What is a transaction in SQLite (`beginTransactionNonExclusive` & KTX)?
A transaction executes a group of SQL operations atomically (ACID).
- In modern Android Kotlin (`androidx.core:core-ktx`), use **`db.transaction { ... }`** (or `beginTransactionNonExclusive()` when **WAL** mode is enabled so readers are not blocked during writes!).

### 13. Why should you use transactions in SQLite?
1. Guarantees atomicity (all-or-nothing rollback on failure).
2. Batches disk `fsync()` calls—inserting 1,000 rows in one transaction is orders of magnitude faster than 1,000 auto-commit inserts.

### 14. What is database normalization?
Structuring tables to eliminate redundant data and update anomalies (1NF, 2NF, 3NF), balanced pragmatically against read performance (selective denormalization for mobile feeds).

### 15. How do you prevent SQL injection in Android SQLite?
Always use parameterized `?` placeholders via `selectionArgs` / `bindArgs`—never string-concatenate user input into SQL strings.

### 16. What is the difference between `execSQL()` and `rawQuery()`?
- **`execSQL()`:** Executes non-query statements (`INSERT`, `UPDATE`, `DELETE`, DDL) with no `Cursor` return.
- **`rawQuery()`:** Executes `SELECT` queries and returns a `Cursor`.

### 17. How do you optimize SQLite query performance (`EXPLAIN QUERY PLAN`)?
- Run **`EXPLAIN QUERY PLAN SELECT ...`** to spot expensive `SCAN TABLE` full-table scans vs fast `SEARCH TABLE ... USING INDEX` (or `USING COVERING INDEX`).
- Add targeted indexes (and composite indexes matching `WHERE` + `ORDER BY` column order), select only required columns (avoid `SELECT *`), and use cursor/keyset pagination (`WHERE id < :lastId`) rather than large `OFFSET` scans.
- Use `VACUUM` sparingly (rewrites the whole DB file) or `PRAGMA auto_vacuum = INCREMENTAL`.

### 18. What is Write-Ahead Logging (WAL) in SQLite?
**WAL (`PRAGMA journal_mode = WAL`)** writes changes to a separate `-wal` file (coordinated via `-shm`) instead of mutating the main DB file in-place:
- **Concurrent Readers + 1 Writer:** Readers read a consistent snapshot while a writer appends to the `-wal` file—critical for Room reactive `Flow` UI reads during background sync!
- **Checkpointing:** Periodically merges `-wal` pages back into the main `.db` file (`PRAGMA wal_checkpoint(TRUNCATE)`).

### 19. How do you enable Foreign Key constraints in SQLite?
Foreign keys are **disabled by default** in SQLite. Enable them per connection via `PRAGMA foreign_keys = ON;` or `db.setForeignKeyConstraintsEnabled(true)`.

### 20. How do you handle concurrency in SQLite?
SQLite supports one writer at a time. Enable **WAL mode** (default in Room on modern Android) + `beginTransactionNonExclusive()`, keep write transactions short on a dedicated background dispatcher, and avoid holding open transactions across network calls.

### 21. What are Prepared Statements (`SQLiteStatement`)?
Prepared statements pre-compile SQL bytecode once (`INSERT INTO users (name, email) VALUES (?, ?)`), improving throughput during bulk inserts and preventing SQL injection.

### 22. How do you handle `NULL` values in SQLite?
Use `IS NULL` / `IS NOT NULL` (never `= NULL`, which evaluates to `UNKNOWN`):
```sql
SELECT * FROM users WHERE email IS NULL;
```

### 23. What happens on `ALTER TABLE` schema changes?
SQLite supports `ALTER TABLE ... RENAME TO`, `ADD COLUMN`, `RENAME COLUMN`, and `DROP COLUMN` (added upstream in SQLite 3.35.0, which on Android platform SQLite is only available starting in **Android 14 / API 34+** since API 31–33 bundle SQLite 3.32.2). Unless targeting `minSdk >= 34` or using a bundled SQLite driver (`BundledSQLiteDriver`), dropping or altering column types/constraints safely requires creating a new table, copying rows, dropping the old table, and renaming.
