## **Advanced Navigation (Type-Safe Graphs, Deep Links & Multi-Backstack)**

### 57. How to implement Type-Safe Nested Navigation?

**Answer:**
With Navigation 2.8+, annotate both nested graph containers and leaf destinations with `@Serializable` and group sub-graphs using `navigation<GraphRoute>(startDestination = ...)`:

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
Attach `navDeepLink<Route>(basePath = ...)` directly to `composable<Route>` so path/query parameters automatically map to the `@Serializable` properties:

```kotlin
@Serializable
data class ProductRoute(val productId: Int)

@Composable
fun ProductDeepLinkNavHost() {
    val navController = rememberNavController()

    NavHost(navController = navController, startDestination = MainRoute) {
        composable<MainRoute> { MainScreen(onNavigateToProfile = {}) }

        composable<ProductRoute>(
            deepLinks = listOf(
                navDeepLink<ProductRoute>(basePath = "https://myapp.com/product"),
                navDeepLink<ProductRoute>(basePath = "myapp://product")
            )
        ) { backStackEntry ->
            val route: ProductRoute = backStackEntry.toRoute()
            ProductScreen(productId = route.productId)
        }
    }
}
```

*(Declare `<intent-filter android:autoVerify="true">` for `https://myapp.com` in `AndroidManifest.xml` with `.well-known/assetlinks.json` for verified App Links.)*

---

### 59. How to implement Bottom Navigation with Multiple Back Stacks?

**Answer:**
Derive the selected tab directly from **`navController.currentBackStackEntryAsState()`** (`currentDestination?.hierarchy`)—never duplicate it in a separate `rememberSaveable` index, or system Back presses and deep links will desynchronize the highlighted tab!

```kotlin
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
                        icon = { Icon(item.icon, contentDescription = item.label) },
                        label = { Text(item.label) }
                    )
                }
            }
        }
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = HomeRoute,
            modifier = Modifier.padding(padding)
        ) {
            composable<HomeRoute> { HomeScreen() }
            composable<SearchRoute> { SearchScreen() }
            composable<ProfileRoute> { ProfileScreen() }
        }
    }
}
```
