## **Navigation (Type-Safe Navigation 2.8+)**

### 20. How does Navigation work in Compose?

**Answer:**
Compose Navigation uses `NavHost` and `NavController` to manage back stacks and screen transitions. Starting with **Jetpack Navigation 2.8.0**, **Type-Safe Navigation** backed by `@Serializable` objects and data classes replaces fragile string-template routes (requires `navigation-compose:2.8.0+`, the `org.jetbrains.kotlin.plugin.serialization` Gradle plugin, and `kotlinx-serialization-json`; legacy pre-2.8 codebases still use string routes such as `"detail/{itemId}"`).

```kotlin
import kotlinx.serialization.Serializable

// 1. Define type-safe destinations
@Serializable
data object Home

@Serializable
data class Detail(val itemId: Int)

// 2. Wire NavHost with typed routes
@Composable
fun AppNavigation() {
    val navController = rememberNavController()

    NavHost(navController = navController, startDestination = Home) {
        composable<Home> {
            HomeScreen(
                onNavigateToDetail = { id ->
                    navController.navigate(Detail(itemId = id))
                }
            )
        }

        composable<Detail> { backStackEntry ->
            val detail: Detail = backStackEntry.toRoute()
            DetailScreen(id = detail.itemId)
        }
    }
}
```

---

### 21. How should you pass arguments in Compose Navigation?

**Answer:**
Pass **minimal immutable identifiers** (like `userId`, `itemId`, or filter enums) inside your `@Serializable` route class and fetch full domain objects from your Repository/Cache in the destination `ViewModel` (`SavedStateHandle.toRoute<Detail>()`).

```kotlin
@Serializable
data class Profile(
    val userId: String,
    val showFollowersTab: Boolean = false
)

// Navigating
navController.navigate(Profile(userId = "user_42", showFollowersTab = true))

// Reading inside ViewModel (survives process death automatically!)
class ProfileViewModel(
    savedStateHandle: SavedStateHandle,
    private val userRepository: UserRepository
) : ViewModel() {
    private val route = savedStateHandle.toRoute<Profile>()
    val user = userRepository.observeUser(route.userId)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)
}
```

**Avoid passing large/complex objects directly in navigation arguments:**
- Navigation arguments are stored in a `Bundle` (which shares the 1 MB Binder limit and risks `TransactionTooLargeException` on process death).
- Passing IDs keeps the Single Source of Truth in your repository/database so updates stay consistent across screens.

*(For nested graphs, deep links, and multi-backstack bottom navigation, see [18. Advanced Navigation](./18_Advanced_Navigation.md).)*
