# 🪨 SQLite & GRDB
> **Targeted for iOS Developers**
> **Note:** Raw SQL and Lightweight Wrappers.

![SQLite](https://img.shields.io/badge/Storage-SQLite-blue?style=for-the-badge&logo=sqlite&logoColor=white)

---

## 📖 Table of Contents
- [Q1. Why choose SQLite over Core Data?](#q1-why-choose-sqlite-over-core-data)
- [Q2. Popular Libraries?](#q2-popular-libraries)
- [Q3. WAL Mode?](#q3-wal-mode)

---

### Q1. Why choose SQLite over Core Data?

**Answer:**
- **Performance**: For massive bulk inserts, raw SQL is faster.
- **Portability**: Code/Schemas can be shared with Android/Backend.
- **Simplicity**: If you just need a simple table lookup without object graph overhead.
- **Control**: Full control over specific queries and indexes.

### Q2. Popular Libraries?

**Answer:**
- **GRDB.swift**: A "toolkit for SQLite databases". Highly recommended. Type-safe, supports WAL mode, concurrency.
- **SQLite.swift**: Type-safe wrapper.
- **FMDB**: Objective-C wrapper (Legacy).

### Q3. WAL Mode?

**Answer:**
**Write-Ahead Logging**.
Allows simultaneous multiple Readers and a single Writer at a time.
- Without WAL: A write locks the database (readers block).
- With WAL: Writers append changes to a separate `-wal` file (checkpointed to the main DB later); readers read from both the DB file and the WAL log.
Essential for performant apps.
