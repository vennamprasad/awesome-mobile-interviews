## **Advanced Navigation (Type-Safe Graphs, Deep Links & Multi-Backstack)**

### 57. How to implement Type-Safe Nested Navigation?

**Answer:**
These examples use Navigation Compose 2.x from 2.8.0 and the [serialization setup in lesson 07](./07_Navigation.md). Annotate graph and leaf routes with `@Serializable`. Use `navigation<GraphRoute>(startDestination = ...)` to group the destinations. The excerpts assume app-provided screen composables and standard Compose imports.

```kotlin
@Serializable data object MainRoute
@Serializable data object ProfileGraph
@Serializable data object ProfileDetailsRoute
@Serializable data object ProfileSettingsRoute

@Composable
fun AppNavigation() {
    val navController = rememberNavController()

    NavHost(navController = navController, startDestination = MainRoute) {
        composable<MainRoute> {
            MainScreen(
                onNavigateToProfile = { navController.navigate(ProfileGraph) }
            )
        }

        navigation<ProfileGraph>(startDestination = ProfileDetailsRoute) {
            composable<ProfileDetailsRoute> {
                ProfileDetailsScreen(
                    onNavigateToSettings = { navController.navigate(ProfileSettingsRoute) }
                )
            }
            composable<ProfileSettingsRoute> {
                SettingsScreen()
            }
        }
    }
}
```

---

### 58. How to handle Deep Links in Type-Safe Compose Navigation?

**Answer:**
Attach a typed `navDeepLink` to the destination. For this required integer ID, the example links end in a path segment such as `/42`. The example reuses `MainRoute` from question 57. Treat incoming IDs as untrusted. Check the ID and the current user’s authorization before exposing product data.

```kotlin
@Serializable
data class ProductRoute(val productId: Int)

@Composable
fun ProductDeepLinkNavHost() {
    val navController = rememberNavController()

    NavHost(navController = navController, startDestination = MainRoute) {
        composable<MainRoute> {
            Button(onClick = { navController.navigate(ProductRoute(42)) }) {
                Text("Open sample product")
            }
        }

        composable<ProductRoute>(
            deepLinks = listOf(
                navDeepLink<ProductRoute>(basePath = "https://example.com/product"),
                navDeepLink<ProductRoute>(basePath = "myapp://product")
            )
        ) { backStackEntry ->
            val route: ProductRoute = backStackEntry.toRoute()
            if (route.productId > 0) {
                // ProductScreen must check access before displaying protected data.
                ProductScreen(productId = route.productId)
            } else {
                Text("Invalid product ID")
            }
        }
    }
}
```

For external launches, add separate `VIEW` intent filters with `DEFAULT` and `BROWSABLE` categories to the exported host Activity. Use a verified web filter with `android:autoVerify="true"`, host `example.com` and path prefix `/product/`. Replace the placeholder with a domain you control and publish the package and signing certificate association at `https://example.com/.well-known/assetlinks.json`. The custom scheme needs its own filter with scheme `myapp` and host `product`. Other apps can claim that scheme.

---

### 59. How to implement Bottom Navigation with Multiple Back Stacks?

**Answer:**
Derive the selected tab from `currentBackStackEntryAsState()` and the destination hierarchy. The example registers one destination per tab. To retain selection on detail screens, give each tab a nested graph, navigate to its graph route and match that graph in the hierarchy. `saveState` saves popped destinations and `restoreState` restores a previously saved stack when available.

```kotlin
import androidx.compose.foundation.layout.consumeWindowInsets
import androidx.navigation.NavDestination.Companion.hasRoute
import androidx.navigation.NavDestination.Companion.hierarchy
import androidx.navigation.NavGraph.Companion.findStartDestination
import kotlinx.serialization.Serializable

@Serializable data object HomeRoute
@Serializable data object SearchRoute
@Serializable data object ProfileRoute

enum class BottomNavItem(
    val route: Any,
    val icon: ImageVector,
    val label: String
) {
    Home(HomeRoute, Icons.Default.Home, "Home"),
    Search(SearchRoute, Icons.Default.Search, "Search"),
    Profile(ProfileRoute, Icons.Default.Person, "Profile")
}

@Composable
fun MainBottomNavScreen() {
    val navController = rememberNavController()
    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentDestination = navBackStackEntry?.destination

    Scaffold(
        bottomBar = {
            NavigationBar {
                BottomNavItem.entries.forEach { item ->
                    val selected = currentDestination?.hierarchy?.any {
                        it.hasRoute(item.route::class)
                    } == true

                    NavigationBarItem(
                        selected = selected,
                        onClick = {
                            navController.navigate(item.route) {
                                popUpTo(navController.graph.findStartDestination().id) {
                                    saveState = true
                                }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        icon = { Icon(item.icon, contentDescription = null) },
                        label = { Text(item.label) }
                    )
                }
            }
        }
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = HomeRoute,
            modifier = Modifier.padding(padding).consumeWindowInsets(padding)
        ) {
            composable<HomeRoute> { HomeScreen() }
            composable<SearchRoute> { SearchScreen() }
            composable<ProfileRoute> { ProfileScreen() }
        }
    }
}
```
