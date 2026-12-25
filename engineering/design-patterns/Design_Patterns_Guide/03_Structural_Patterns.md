## **Structural Patterns**

### Q5. What is the Adapter Pattern?

**Answer:**
Adapter Pattern allows incompatible interfaces to work together by wrapping an object with a compatible interface.

**RecyclerView Adapter:**
```kotlin
data class User(val id: Int, val name: String, val email: String)

class UserAdapter(
    private val users: List<User>,
    private val onItemClick: (User) -> Unit
) : RecyclerView.Adapter<UserAdapter.UserViewHolder>() {

    inner class UserViewHolder(private val binding: ItemUserBinding) :
        RecyclerView.ViewHolder(binding.root) {

        fun bind(user: User) {
            binding.apply {
                tvName.text = user.name
                tvEmail.text = user.email
                root.setOnClickListener { onItemClick(user) }
            }
        }
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): UserViewHolder {
        val binding = ItemUserBinding.inflate(
            LayoutInflater.from(parent.context),
            parent,
            false
        )
        return UserViewHolder(binding)
    }

    override fun onBindViewHolder(holder: UserViewHolder, position: Int) {
        holder.bind(users[position])
    }

    override fun getItemCount() = users.size
}

// Usage
val adapter = UserAdapter(userList) { user ->
    Toast.makeText(context, "Clicked: ${user.name}", Toast.LENGTH_SHORT).show()
}
recyclerView.adapter = adapter
```

**Interface Adapter:**
```kotlin
// Third-party library with incompatible interface
class ThirdPartyImageLoader {
    fun fetchImage(url: String): Bitmap { /* ... */ }
}

// Our application interface
interface ImageLoader {
    suspend fun loadImage(url: String): Bitmap
}

// Adapter
class ImageLoaderAdapter(
    private val thirdPartyLoader: ThirdPartyImageLoader
) : ImageLoader {
    override suspend fun loadImage(url: String): Bitmap {
        return withContext(Dispatchers.IO) {
            thirdPartyLoader.fetchImage(url)
        }
    }
}

// Usage
val imageLoader: ImageLoader = ImageLoaderAdapter(ThirdPartyImageLoader())
val bitmap = imageLoader.loadImage("https://example.com/image.jpg")
```

**Android Examples:**
- RecyclerView.Adapter
- ViewPager2 Adapter
- Array Adapter
- Cursor Adapter

**When to use:**
- Integrate third-party libraries
- Make legacy code work with new code
- RecyclerView/ListView data binding

---

### Q6. What is the Decorator Pattern?

**Answer:**
Decorator Pattern adds new functionality to objects dynamically without altering their structure.

**Implementation:**
```kotlin
interface Coffee {
    fun cost(): Double
    fun description(): String
}

class SimpleCoffee : Coffee {
    override fun cost() = 2.0
    override fun description() = "Simple Coffee"
}

abstract class CoffeeDecorator(
    private val coffee: Coffee
) : Coffee {
    override fun cost() = coffee.cost()
    override fun description() = coffee.description()
}

class MilkDecorator(coffee: Coffee) : CoffeeDecorator(coffee) {
    override fun cost() = super.cost() + 0.5
    override fun description() = super.description() + ", Milk"
}

class SugarDecorator(coffee: Coffee) : CoffeeDecorator(coffee) {
    override fun cost() = super.cost() + 0.2
    override fun description() = super.description() + ", Sugar"
}

// Usage
var coffee: Coffee = SimpleCoffee()
coffee = MilkDecorator(coffee)
coffee = SugarDecorator(coffee)
println("${coffee.description()} costs $${coffee.cost()}")
// Simple Coffee, Milk, Sugar costs $2.7
```

**Android Context Wrapper (configuring a base `Context`):**
```kotlin
object FontScaleContextWrapper {
    fun wrap(base: Context, scale: Float = 1.2f): Context {
        val config = Configuration(base.resources.configuration).apply {
            fontScale = scale
        }
        return base.createConfigurationContext(config)
    }
}

// Usage in Activity (prefer AppCompatDelegate / configuration resources in production)
override fun attachBaseContext(newBase: Context) {
    super.attachBaseContext(FontScaleContextWrapper.wrap(newBase))
}
```

**Interceptor Pattern (OkHttp):**
```kotlin
class LoggingInterceptor : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request()
        Log.d("API", "Request: ${request.url}")

        val response = chain.proceed(request)
        Log.d("API", "Response: ${response.code}")

        return response
    }
}

class AuthInterceptor(private val token: String) : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request().newBuilder()
            .addHeader("Authorization", "Bearer $token")
            .build()
        return chain.proceed(request)
    }
}

// Usage
val client = OkHttpClient.Builder()
    .addInterceptor(LoggingInterceptor())
    .addInterceptor(AuthInterceptor(token))
    .build()
```

**When to use:**
- Add functionality without modifying original class
- Runtime behavior modification
- Alternative to subclassing

---

### Q7. What is the Facade Pattern?

**Answer:**
Facade Pattern provides a simplified interface to a complex subsystem.

**Implementation:**
```kotlin
// Complex subsystem classes
class ApiService {
    suspend fun fetchData(): String { /* ... */ }
}

class DatabaseManager {
    suspend fun saveData(data: String) { /* ... */ }
    suspend fun getData(): String { /* ... */ }
}

class CacheManager {
    fun cacheData(data: String) { /* ... */ }
    fun getCachedData(): String? { /* ... */ }
}

class PreferencesManager {
    fun savePreference(key: String, value: String) { /* ... */ }
}

// Facade
class DataManagerFacade(
    private val apiService: ApiService,
    private val database: DatabaseManager,
    private val cache: CacheManager,
    private val preferences: PreferencesManager
) {
    suspend fun getUserData(userId: String): String {
        // Check cache first
        cache.getCachedData()?.let { return it }

        // Try database
        val dbData = database.getData()
        if (dbData.isNotEmpty()) {
            cache.cacheData(dbData)
            return dbData
        }

        // Fetch from API
        val apiData = apiService.fetchData()
        database.saveData(apiData)
        cache.cacheData(apiData)
        preferences.savePreference("last_sync", System.currentTimeMillis().toString())

        return apiData
    }
}

// Usage (simple interface)
val facade = DataManagerFacade(api, db, cache, prefs)
val data = facade.getUserData("123")
```

**Real Android Example - Media Player Facade:**
```kotlin
class MediaPlayerFacade {
    private var mediaPlayer: MediaPlayer? = null
    private var isPrepared = false

    fun playAudio(url: String, onPrepared: () -> Unit = {}) {
        stop()
        mediaPlayer = MediaPlayer().apply {
            setDataSource(url)
            setOnPreparedListener {
                isPrepared = true
                start()
                onPrepared()
            }
            setOnErrorListener { _, _, _ ->
                Log.e("MediaPlayer", "Error playing audio")
                stop()
                true
            }
            prepareAsync()
        }
    }

    fun pause() {
        if (isPrepared && mediaPlayer?.isPlaying == true) {
            mediaPlayer?.pause()
        }
    }

    fun resume() {
        if (isPrepared && mediaPlayer?.isPlaying == false) {
            mediaPlayer?.start()
        }
    }

    fun stop() {
        mediaPlayer?.apply {
            if (isPlaying) stop()
            release()
        }
        mediaPlayer = null
        isPrepared = false
    }

    fun seekTo(position: Int) {
        if (isPrepared) {
            mediaPlayer?.seekTo(position)
        }
    }
}

// Usage (pause/resume work after prepareAsync completes)
val player = MediaPlayerFacade()
player.playAudio("https://example.com/audio.mp3") {
    // Player is now prepared and playing
}
```

**When to use:**
- Simplify complex APIs
- Provide high-level interface
- Reduce dependencies on subsystems

---

### Q8. What is the Proxy Pattern?

**Answer:**
Proxy Pattern provides a placeholder for another object to control access to it.

**Virtual Proxy (Lazy Loading):**
```kotlin
interface Image {
    fun display()
}

class RealImage(private val filename: String) : Image {
    init {
        loadFromDisk()
    }

    private fun loadFromDisk() {
        println("Loading $filename from disk...")
        Thread.sleep(1000) // Simulate expensive operation
    }

    override fun display() {
        println("Displaying $filename")
    }
}

class ProxyImage(private val filename: String) : Image {
    private var realImage: RealImage? = null

    override fun display() {
        if (realImage == null) {
            realImage = RealImage(filename)
        }
        realImage?.display()
    }
}

// Usage
val image: Image = ProxyImage("photo.jpg")
// Image not loaded yet
image.display() // Now loads and displays
image.display() // Just displays (already loaded)
```

**Protection Proxy:**
```kotlin
interface UserManager {
    fun deleteUser(userId: Int)
    fun updateUser(userId: Int, data: UserData)
}

class RealUserManager : UserManager {
    override fun deleteUser(userId: Int) {
        println("User $userId deleted")
    }

    override fun updateUser(userId: Int, data: UserData) {
        println("User $userId updated")
    }
}

class UserManagerProxy(
    private val realManager: UserManager,
    private val currentUserRole: String
) : UserManager {
    override fun deleteUser(userId: Int) {
        if (currentUserRole == "ADMIN") {
            realManager.deleteUser(userId)
        } else {
            throw SecurityException("Only admins can delete users")
        }
    }

    override fun updateUser(userId: Int, data: UserData) {
        if (currentUserRole in listOf("ADMIN", "MODERATOR")) {
            realManager.updateUser(userId, data)
        } else {
            throw SecurityException("Insufficient permissions")
        }
    }
}
```

**Android - Glide as Proxy:**
```kotlin
// Glide acts as a proxy for image loading
Glide.with(context)
    .load(imageUrl)
    .placeholder(R.drawable.placeholder) // Show while loading
    .error(R.drawable.error) // Show on error
    .into(imageView)
```

**When to use:**
- Lazy loading of expensive objects
- Access control
- Remote proxy for network objects
- Caching proxy

---

### Additional GoF Structural Patterns

#### Bridge
- **In plain words:** Split a class into two separate hierarchies — *abstraction* and *implementation* — so both can vary independently.
- **Analogy:** A remote control (abstraction) works with a TV or soundbar (implementation) without creating `SonyTvRemote`, `SamsungTvRemote`, `BoseSoundbarRemote`, etc.

```mermaid
classDiagram
    class Shape {
        <<abstract>>
        #renderer: Renderer
        +draw()
    }
    class Circle {
        -radius: Float
        +draw()
    }
    class Renderer {
        <<interface>>
        +drawCircle(radius)
    }
    Shape <|-- Circle
    Shape o-- Renderer
    Renderer <|.. CanvasRenderer
    Renderer <|.. VectorRenderer
```

```kotlin
interface Renderer {
    fun drawCircle(radius: Float)
}

class CanvasRenderer : Renderer {
    override fun drawCircle(radius: Float) = println("Drawing on Android Canvas: r=$radius")
}

class VectorRenderer : Renderer {
    override fun drawCircle(radius: Float) = println("Drawing SVG vector: r=$radius")
}

abstract class Shape(protected val renderer: Renderer) {
    abstract fun draw()
}

class Circle(renderer: Renderer, private val radius: Float) : Shape(renderer) {
    override fun draw() = renderer.drawCircle(radius)
}
```

**When to use:**
- Avoiding class explosion when combining multiple independent dimensions (e.g., UI widgets × themes, analytics events × providers).

---

#### Composite
- **In plain words:** Treat individual objects and groups/trees of objects uniformly through a common interface.
- **Analogy:** Files and folders in a file manager — both support `size()` and `delete()`.
- **Android examples:** `View` / `ViewGroup` hierarchy (`draw()`, `measure()`), Jetpack Compose `LayoutNode` tree, nested navigation menus.

```mermaid
flowchart TD
    Root["Group (Root Screen)"] --> Header["Leaf (Header)"]
    Root --> List["Group (List Container)"]
    List --> Item1["Leaf (Row 1)"]
    List --> Item2["Leaf (Row 2)"]
```

```kotlin
sealed interface UiNode {
    fun totalVisibilityCount(): Int

    data class Leaf(val id: String, val isVisible: Boolean) : UiNode {
        override fun totalVisibilityCount(): Int = if (isVisible) 1 else 0
    }

    data class Group(val children: List<UiNode>) : UiNode {
        override fun totalVisibilityCount(): Int =
            children.sumOf { it.totalVisibilityCount() }
    }
}
```

**When to use:**
- Representing recursive part-whole hierarchies (UI trees, nested comments, file trees, menu structures).

---

#### Flyweight
- **In plain words:** Minimize memory usage by sharing immutable common state across many similar objects.
- **Analogy:** A library lending one shared copy of a book to many readers instead of printing a personal copy for every visit.
- **Android examples:** `RecyclerView.RecycledViewPool`, `Message.obtain()`, shared `Typeface` / `Drawable` / `Bitmap` caches, JVM `Integer` / `String` pools.

```mermaid
flowchart LR
    C1["Label 1"] --> Pool["Shared TypefaceCache<br/>(Roboto.ttf)"]
    C2["Label 2"] --> Pool
    C3["Label 3"] --> Pool
```

```kotlin
class TypefaceCache(private val loader: (String) -> Typeface) {
    private val cache = mutableMapOf<String, Typeface>()

    fun get(fontAssetPath: String): Typeface {
        return cache.getOrPut(fontAssetPath) { loader(fontAssetPath) }
    }
}
```

**When to use:**
- Rendering or storing thousands of objects that share identical immutable assets or metadata (map markers, list items, fonts, icons).
