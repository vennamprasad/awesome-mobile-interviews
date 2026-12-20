# 📶 Level 1: Offline-First Mobile System Design

> **Architecting resilient offline-first mobile applications: Single Source of Truth (SSOT), optimistic UI updates, the Transactional Outbox Pattern, conflict resolution (LWW vs. CRDTs), and two-way sync with Room and WorkManager.**

---

## 📌 Executive Summary & Interview Framing

In a Senior or Staff Mobile System Design interview, **"Design an Offline-First Application"** (e.g., Google Keep, Slack, or an offline-capable E-commerce app) is one of the most frequently asked problems.

The key to passing this round is avoiding the rookie mistake: **making network calls directly from ViewModels and caching the response as an afterthought**. 

A resilient offline-first system aims to provide:
1. **Immediate Local Interactions**: The UI reflects accepted local actions without waiting for a server round-trip.
2. **Deterministic State Synchronization**: State is primarily driven by a local database as the **Single Source of Truth (SSOT)**.
3. **Reliable Pending Delivery**: Local mutations are queued and retried by background work across process restarts and supported device conditions.

---

## 🏗️ The Single Source of Truth (SSOT) Architecture

```mermaid
flowchart TD
    UI["UI / Compose"]
    Local["Room / SQLite<br/>Single source of truth"]
    Repo["Repository & Sync Engine"]
    Outbox["Outbox table"]
    Worker["Sync Worker"]
    Backend["Backend API"]
    UI -->|Observe Flow| Local
    UI -->|Local mutation| Repo
    Repo -->|Atomic write| Local
    Repo -->|Insert pending mutation| Outbox
    Outbox -->|WorkManager trigger| Worker
    Worker -->|HTTPS / gRPC| Backend
    Backend -->|Accepted / conflict| Worker
    Worker -->|Persist reconciliation| Local
```

---

## 🔄 The Read and Write Paths

### 1. The Read Path (Unidirectional Reactive Stream)
* The UI should normally read local database state rather than network responses directly.
* The UI observes a reactive query from the local database:
  ```kotlin
  @Dao
  interface NoteDao {
      @Query("SELECT * FROM notes WHERE is_deleted = 0 ORDER BY updated_at DESC")
      fun observeActiveNotes(): Flow<List<NoteEntity>>
  }
  ```
* When network data arrives, it is written directly into the database. The Room library automatically re-emits the updated dataset through the `Flow`, re-rendering the UI seamlessly.

---

### 2. The Write Path: The Transactional Outbox Pattern & Optimistic Updates

If a user edits a note or taps "Like" while on an airplane:
1. **Immediate Local Mutation (Optimistic Update)**:
   - Update the local item in the `notes` table with a temporary state (`sync_status = "PENDING_UPDATE"`).
   - Insert a mutation record into the **Outbox Table** within the **same atomic database transaction**.
2. **UI Reflection**: Because the local database was updated, the UI can recompose promptly during normal frame scheduling.
3. **Background Dispatch**: Enqueue unique work after the Room commit. Also scan for pending rows on startup to recover from interruption between commit and enqueue.

```kotlin
@Database(entities = [NoteEntity::class, OutboxEntity::class], version = 1)
abstract class AppDatabase : RoomDatabase() {
    abstract fun noteDao(): NoteDao
    abstract fun outboxDao(): OutboxDao

    // Atomic transaction keeps the outbox and local state consistent
    suspend fun saveNoteOptimistically(note: NoteEntity, mutationType: MutationType) {
        withTransaction {
            // Illustrative DAO allocates a monotonic revision per entity, even across recreation.
            val revision = noteDao().nextRevision(note.id)
            val pending = note.copy(syncStatus = SyncStatus.PENDING, revision = revision)
            noteDao().insertOrUpdate(pending)
            outboxDao().insert(
                OutboxEntity(
                    id = UUID.randomUUID().toString(),
                    entityId = note.id,
                    revision = revision,
                    entityType = "NOTE",
                    mutationType = mutationType,
                    payloadJson = Json.encodeToString(pending),
                    createdAt = System.currentTimeMillis()
                )
            )
        }
    }
}
```

---

## 🗑️ Deletions: Why You Must Use "Tombstoning"

When deletion is server-synchronized, hard-deleting a row locally can be dangerous:
- A later full or incremental sync may not remove the server record until the deletion has been confirmed.
- The app should also support server tombstones or merge policies for records deleted by another device.

### The Tombstone Pattern:
Instead of `DELETE`, set a soft-deletion flag:
```sql
UPDATE notes SET is_deleted = 1, updated_at = :now, sync_status = 'PENDING_DELETE' WHERE id = :id;
```
1. Filter out tombstoned items from the UI queries (`WHERE is_deleted = 0`).
2. When the background sync worker contacts the backend (`DELETE /notes/{id}`):
   - The backend marks the note as deleted.
   - After acknowledgement, remove only the matching tombstone. Preserve a newer local edit or recreation.

---

## ⚔️ Conflict Resolution Strategies

What happens when User A edits Note 1 while offline on their tablet, while User A (or a collaborator) edits Note 1 on their laptop?

```
Device (Offline):  "Buy Milk and Eggs" (Local Time: 10:02 AM)
Server (Online):  "Buy Milk and Bread" (Server Time: 10:01 AM)
```

| Strategy | Mechanism | Pros & Cons | Production Use Case |
| :--- | :--- | :--- | :--- |
| **1. Last-Write-Wins (LWW)** | Compare timestamps; highest timestamp overwrites. | **Pro:** Trivial to implement.<br>**Con:** High risk of data loss; vulnerable to client clock drift (NTP skew). | Simple profile field edits (e.g., updating user bio or display name). |
| **2. Lamport / Vector Clocks** | Logical monotonic version counters incremented on every edit. | **Pro:** Eliminates dependency on physical wall-clock time.<br>**Con:** Requires version metadata exchange on every request. | Multi-device sync (e.g., Notion, Evernote). |
| **3. Client-Side 3-Way Merge** | Compares `Base`, `Client`, and `Server` diffs. | **Pro:** Merges non-overlapping field changes automatically.<br>**Con:** Complex logic; requires storing the baseline snapshot. | Complex enterprise forms, multi-field record edits. |
| **4. User Prompt (Manual)** | Detect conflict and prompt user: "Keep local or server version?" | **Pro:** Zero accidental data destruction.<br>**Con:** Poor UX; interrupts user workflow. | Critical documents, financial records. |
| **5. CRDTs (Conflict-Free Replicated Data Types)** | Mathematically provable convergence (State-based or Operation-based). | **Pro:** Seamless collaborative editing without central locking.<br>**Con:** Memory/storage overhead (growing tombstones). | Collaborative tools (Google Docs, Figma, Apple Notes). |

---

## ⚙️ Reliable Delivery with Android WorkManager

Do not rely on an unpersisted coroutine launched in `viewModelScope` as the only path for backend synchronization. Android or process lifecycle changes can cancel or interrupt in-process work.

Use **WorkManager** with constraints and exponential backoff. The Kotlin-style pseudocode assumes a serialized queue per account and server-side deduplication by stable mutation ID. DAO helpers compare the mutation revision with the current local revision inside the transaction. Production clients should honor Retry-After, refresh expired credentials and bound retries.

```kotlin
// Requires HiltWorkerFactory configuration in Application (implements Configuration.Provider)
@HiltWorker
class SyncOutboxWorker @AssistedInject constructor(
    @Assisted appContext: Context,
    @Assisted workerParams: WorkerParameters,
    private val db: AppDatabase,
    private val api: NotesApi
) : CoroutineWorker(appContext, workerParams) {

    override suspend fun doWork(): Result = withContext(Dispatchers.IO) {
        // Return only the oldest eligible mutation per entity. A parked predecessor blocks its successors.
        val pendingMutations = db.outboxDao().getOldestPendingMutations(batchSize = 20)

        if (pendingMutations.isEmpty()) {
            return@withContext Result.success()
        }

        for (mutation in pendingMutations) {
            try {
                when (mutation.mutationType) {
                    MutationType.UPSERT -> {
                        val response = api.syncNote(mutation.payloadJson, idempotencyKey = mutation.id)
                        if (response.isSuccessful) {
                            db.withTransaction {
                                db.outboxDao().deleteById(mutation.id)
                                db.noteDao().markSyncedIfCurrent(mutation.entityId, mutation.revision)
                            }
                        } else if (response.code() == 409) {
                            // Conflict detected! Trigger merge strategy
                            handleConflict(mutation, response.errorBody())
                        } else if (response.code() == 408 || response.code() == 429) {
                            return@withContext Result.retry()
                        } else if (response.code() in 400..499) {
                            // Park for explicit recovery, including reauthentication.
                            db.outboxDao().markFailed(mutation.id)
                        } else {
                            // 5xx Server Error -> Retry with exponential backoff
                            return@withContext Result.retry()
                        }
                    }
                    MutationType.DELETE -> {
                        val response = api.deleteNote(mutation.entityId, idempotencyKey = mutation.id)
                        if (response.isSuccessful) {
                            db.withTransaction {
                                db.outboxDao().deleteById(mutation.id)
                                db.noteDao().deleteTombstoneIfCurrent(mutation.entityId, mutation.revision)
                            }
                        } else if (response.code() == 409) {
                            handleConflict(mutation, response.errorBody())
                        } else if (response.code() == 408 || response.code() == 429) {
                            return@withContext Result.retry()
                        } else if (response.code() in 400..499) {
                            db.outboxDao().markFailed(mutation.id)
                        } else {
                            return@withContext Result.retry()
                        }
                    }
                }
            } catch (e: IOException) {
                currentCoroutineContext().ensureActive()
                // Request another attempt with backoff.
                return@withContext Result.retry()
            }
        }

        if (db.outboxDao().getOldestPendingMutations(batchSize = 1).isEmpty()) {
            Result.success()
        } else {
            Result.retry() // Simple bounded batch. Backoff also applies to this continuation.
        }
    }

    private suspend fun handleConflict(mutation: OutboxEntity, errorBody: ResponseBody?) {
        // Persist the conflict for explicit reconciliation and block dependent mutations.
        errorBody.use { db.outboxDao().parkConflict(mutation.id, it?.string()) }
    }
}
```

### Scheduling with Network Constraints
```kotlin
val syncConstraints = Constraints.Builder()
    .setRequiredNetworkType(NetworkType.CONNECTED)
    .build()

val syncWorkRequest = OneTimeWorkRequestBuilder<SyncOutboxWorker>()
    .setConstraints(syncConstraints)
    .setBackoffCriteria(
        BackoffPolicy.EXPONENTIAL,
        WorkRequest.MIN_BACKOFF_MILLIS, // 10 seconds
        TimeUnit.MILLISECONDS
    )
    .build()

WorkManager.getInstance(context).enqueueUniqueWork(
    "outbox_sync_work",
    ExistingWorkPolicy.APPEND_OR_REPLACE,
    syncWorkRequest
)
```

---

## 🎯 Staff / Lead Interview Questions & Scenarios

### Q1: "How do you generate unique IDs for new records created offline without colliding with IDs generated by other users or the server?"
* **Answer**:
  - Avoid using server auto-incrementing integer IDs as the sole client-side identity for offline-created records. Independent devices can generate conflicting or duplicate local keys.
  - **Solution**: Use **UUID v4** or **UUID v7** (time-ordered UUIDs) or **ULIDs** (Universally Unique Lexicographically Sortable Identifiers) generated directly on the mobile client.
  - Client-generated UUIDs are globally unique with near-zero probability of collision and allow the app to establish relationships between child records (e.g., attaching an image to a note) completely offline before any network connection exists.

### Q2: "How do you handle pagination in an offline-first app where local database items and server items might diverge?"
* **Answer**:
  - Standard offset-based pagination (`page=2&limit=20`) breaks when local insertions shift offsets.
  - **Architecture Solution**:
    1. Implement **Cursor-based pagination** using an immutable, monotonic sort key (e.g., `(created_at, id)`).
    2. Maintain a separate `RemoteKeys` table in Room to store the `prevKey` and `nextKey` cursors for each item (standard Jetpack `RemoteMediator` pattern).
    3. The UI queries Room via `PagingSource`. When the user scrolls near the end, `RemoteMediator` fetches the next cursor batch from the network, inserts it into Room within a transaction, and the UI paginates seamlessly from disk.
