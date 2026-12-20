## **6. Coordinating Network + Database (Offline-First)**

### **Problem**: Emit cached data immediately, refresh from the network, and handle failures without breaking cancellation

```kotlin
sealed interface SyncResult<out T> {
    data class Data<T>(val value: T, val isStale: Boolean = false) : SyncResult<T>
    data class Error(val cause: Throwable) : SyncResult<Nothing>
}

class ArticleRepository(
    private val api: ArticleApi,
    private val dao: ArticleDao
) {
    // One-shot suspend read with cache fallback
    suspend fun getArticle(id: String): Article {
        return try {
            val fresh = api.fetchArticle(id)
            dao.insertArticle(fresh)
            fresh
        } catch (e: CancellationException) {
            throw e
        } catch (e: IOException) {
            dao.getArticle(id) ?: throw e
        }
    }

    // Reactive stream: emit cached DB state first, then refresh from network
    fun observeArticle(id: String): Flow<SyncResult<Article>> = flow {
        val cached = dao.getArticle(id)
        if (cached != null) {
            emit(SyncResult.Data(cached, isStale = true))
        }

        try {
            val fresh = api.fetchArticle(id)
            dao.insertArticle(fresh)
            emitAll(dao.observeArticle(id).filterNotNull().map { SyncResult.Data(it, isStale = false) })
        } catch (e: CancellationException) {
            throw e // Always rethrow coroutine cancellation
        } catch (e: Exception) {
            if (cached == null) {
                emit(SyncResult.Error(e))
            } else {
                // Keep observing local cache updates and surface non-fatal sync error if needed
                Log.w("ArticleRepo", "Background refresh failed; serving cached article", e)
                emitAll(dao.observeArticle(id).filterNotNull().map { SyncResult.Data(it, isStale = true) })
            }
        }
    }
}
```

> See also [06. Offline-First Cache & Network](../03_flows_and_channels/06_offline_first_cache_and_network.md) for the full `Resource<T>` reactive Flow pattern with `emitAll`.
