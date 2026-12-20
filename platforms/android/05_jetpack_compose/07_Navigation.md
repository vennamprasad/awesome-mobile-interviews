## **Navigation (Type-Safe Navigation 2.8+)**

### 20. How does Navigation work in Compose?

**Answer:**
Navigation Compose uses a `NavHost` to display destinations and a `NavController` to manage the back stack. Navigation 2.8.0+ supports type-safe routes alongside string routes. Apply `org.jetbrains.kotlin.plugin.serialization` with the Kotlin plugin version and use `androidx.navigation:navigation-compose` 2.8.0 or later in the 2.x series. The [Android setup example](https://developer.android.com/guide/navigation) includes `kotlinx-serialization-json`. Pass the route object directly to `navigate`.

```kotlin
import androidx.compose.runtime.Composable
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.toRoute
import kotlinx.serialization.Serializable

// 1. Define type-safe destinations
@Serializable
data object Home

@Serializable
data class Detail(val itemId: Int)

// 2. Wire NavHost with typed routes
@Composable
fun ItemNavigation(
    homeContent: @Composable (onOpenItem: (Int) -> Unit) -> Unit,
    detailContent: @Composable (itemId: Int) -> Unit
) {
    val navController = rememberNavController()

    NavHost(navController = navController, startDestination = Home) {
        composable<Home> {
            homeContent { id -> navController.navigate(Detail(itemId = id)) }
        }

        composable<Detail> { backStackEntry ->
            val detail: Detail = backStackEntry.toRoute()
            detailContent(detail.itemId)
        }
    }
}
```

---

### 21. How should you pass arguments in Compose Navigation?

**Answer:**
Pass **minimal immutable identifiers** (like `userId`, `itemId`, or filter enums) inside your `@Serializable` route class and fetch full domain objects from your Repository/Cache in the destination `ViewModel` (`SavedStateHandle.toRoute<Detail>()`).

Put these declarations in a separate Kotlin file. To extend the graph above, add a profile destination. Add a `profileContent: @Composable (Profile) -> Unit` parameter to `ItemNavigation`. Call `profileDestination(profileContent)` inside the `NavHost` builder and `navController.openProfile("user_42")` from an event callback on that controller. Supply a destination-scoped `ProfileViewModel` through a factory or dependency injection using that entry’s `SavedStateHandle`. The app’s `UserRepository.observeUser` returns a Flow of user data. The initial null represents data that has not loaded yet.

```kotlin
import androidx.compose.runtime.Composable
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.navigation.NavController
import androidx.navigation.NavGraphBuilder
import androidx.navigation.compose.composable
import androidx.navigation.toRoute
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import kotlinx.serialization.Serializable

@Serializable
data class Profile(
    val userId: String,
    val showFollowersTab: Boolean = false
)

fun NavGraphBuilder.profileDestination(
    content: @Composable (Profile) -> Unit
) {
    composable<Profile> { entry -> content(entry.toRoute<Profile>()) }
}

fun NavController.openProfile(userId: String) {
    navigate(Profile(userId = userId, showFollowersTab = true))
}

// A new ViewModel can read the arguments if Android restores the destination.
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
- Keep saved arguments small. Binder’s roughly 1 MB transaction buffer is shared by concurrent transactions in a process. Large saved-state transfers can fail with `TransactionTooLargeException`.
- Passing IDs keeps the Single Source of Truth in your repository/database so updates stay consistent across screens.

*(For nested graphs, deep links, and multi-backstack bottom navigation, see [18. Advanced Navigation](./18_Advanced_Navigation.md).)*
