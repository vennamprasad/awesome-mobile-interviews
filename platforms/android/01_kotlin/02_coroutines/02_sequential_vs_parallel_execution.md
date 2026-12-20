## **2. Sequential vs Parallel Execution**

### **Problem**: Fetching data from multiple APIs efficiently without losing structured concurrency

**Sequential (Takes sum of all latencies)**:
```kotlin
class UserRepository(private val api: UserApi) {
    suspend fun loadUserProfile(userId: String): UserProfile {
        val user = api.fetchUser(userId)        // e.g., 2.0s
        val posts = api.fetchUserPosts(userId)  // e.g., 1.5s
        val friends = api.fetchFriends(userId)  // e.g., 1.0s
        return UserProfile(user, posts, friends) // ~4.5s total
    }
}
```

**Concurrent requests** (with full overlap, elapsed time approaches the slowest call)
```kotlin
class UserRepository(private val api: UserApi) {
    suspend fun loadUserProfile(userId: String): UserProfile = coroutineScope {
        val userDeferred = async { api.fetchUser(userId) }
        val postsDeferred = async { api.fetchUserPosts(userId) }
        val friendsDeferred = async { api.fetchFriends(userId) }

        UserProfile(
            user = userDeferred.await(),
            posts = postsDeferred.await(),
            friends = friendsDeferred.await()
        ) // ~2.0s total
    }
}
```

**Fan-Out with `awaitAll()` (For Homogeneous Collections)**:
```kotlin
suspend fun fetchAllUsers(ids: List<String>): List<User> = coroutineScope {
    ids.map { id -> async { api.fetchUser(id) } }.awaitAll()
}
```

> [!WARNING]
> **Common Bug — Calling `.await()` Inside the Loop:**
> `ids.map { async { api.fetchUser(it) }.await() }` runs **sequentially** because each iteration suspends on `await()` before the next `async` starts! Always collect all `Deferred` objects first, then call `awaitAll()`.

**Failure Semantics in `coroutineScope`**:
- A non-cancellation failure of an `async` child cancels the scope and requests sibling cancellation. The scope waits for cleanup before rethrowing. Cancelling only one child does not cancel siblings by itself.
- Use `supervisorScope` when partial success is desired (see [03. Error Handling & Supervision](./03_error_handling_and_supervision.md)).

**Dependent Calls (Sequential step followed by parallel fan-out)**:
```kotlin
suspend fun loadUserDetails(username: String): UserDetails {
    val userId = api.getUserId(username) // Step 1: prerequisite

    return coroutineScope {
        val profile = async { api.getProfile(userId) }
        val settings = async { api.getSettings(userId) }
        UserDetails(profile.await(), settings.await())
    }
}
```
