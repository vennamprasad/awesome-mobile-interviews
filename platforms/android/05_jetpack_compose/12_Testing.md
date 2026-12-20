## **Testing & Accessibility Semantics**

### 32. How to test Compose UI (`createComposeRule` & `createAndroidComposeRule`)?

**Answer:**
- **`createComposeRule()`:** Tests isolated composables quickly without launching a specific `Activity`.
- **`createAndroidComposeRule<MainActivity>()`:** Launches a real `Activity` for testing DI (Hilt), navigation, or system back/configuration behavior.

```kotlin
class LoginScreenTest {
    @get:Rule
    val composeTestRule = createComposeRule()

    @Test
    fun login_validInput_displaysWelcome() {
        composeTestRule.setContent {
            MyAppTheme {
                LoginScreen(onLogin = {})
            }
        }

        composeTestRule.onNodeWithText("Email").performTextInput("test@example.com")
        composeTestRule.onNodeWithText("Password").performTextInput("password123")
        composeTestRule.onNodeWithText("Login").performClick()

        composeTestRule.onNodeWithText("Welcome!").assertIsDisplayed()
    }
}
```

---

### 33. How to test ViewModels, Animations (`MainClock`), and State Restoration?

**Answer:**

1. **Inject Fake Repositories & Test ViewModel Integration:**
```kotlin
@Test
fun loadButton_updatesUiFromFakeRepository() {
    val viewModel = HomeViewModel(FakeHomeRepository())

    composeTestRule.setContent {
        HomeScreen(viewModel = viewModel)
    }

    composeTestRule.onNodeWithText("Load Data").performClick()
    composeTestRule.waitUntil(timeoutMillis = 5_000) {
        composeTestRule.onAllNodesWithText("Data loaded").fetchSemanticsNodes().isNotEmpty()
    }
    composeTestRule.onNodeWithText("Data loaded").assertIsDisplayed()
}
```

2. **Testing State Restoration (`StateRestorationTester`):**
Verifies `rememberSaveable` survives configuration changes and process death without spinning up an Activity recreation:
```kotlin
@Test
fun counter_survivesRestoration() {
    val tester = StateRestorationTester(composeTestRule)
    tester.setContent { CounterScreen() }

    composeTestRule.onNodeWithText("Increment").performClick()
    tester.emulateSavedInstanceStateRestore()

    composeTestRule.onNodeWithText("Count: 1").assertIsDisplayed()
}
```

3. **Controlling Animation Clocks (`mainClock`):**
Set `composeTestRule.mainClock.autoAdvance = false` and call `advanceTimeBy(ms)` to assert intermediate animation frames deterministically.

4. **JVM Screenshot Testing:** Tools like **Roborazzi**, **Paparazzi**, and **Compose Preview Screenshot Testing** render `@Preview` composables on the JVM to catch visual regressions in CI without an emulator. *(See also [Jetpack Compose UI Testing & Semantics Architecture](../../../engineering/testing/02_jetpack_compose_ui_testing.md).)*

---

### 34. How do Semantics work for Testing & Accessibility?

**Answer:**
Compose exposes a single **Semantics Tree** used by both **TalkBack / accessibility services** and **`ComposeTestRule`**.
- **Prefer user-facing semantics** (`onNodeWithText`, `onNodeWithContentDescription`) over `testTag` so tests automatically validate accessibility! Use `testTag` only as a fallback when no visible text or description distinguishes elements.
- **`useUnmergedTree = true`:** Clickable containers (`Button`, `ListItem`) merge child semantics into one node. Pass `useUnmergedTree = true` when you need to assert an individual child node inside a merged container.

```kotlin
@Composable
fun SubmitButton(onClick: () -> Unit) {
    // Button merges child Text("Submit") into its semantics automatically; avoid redundant contentDescription
    Button(
        onClick = onClick,
        modifier = Modifier.testTag("submit_btn")
    ) {
        Text("Submit")
    }
}

@Composable
fun CloseIconButton(onClick: () -> Unit) {
    // Icon-only controls lack visible text and require a clear contentDescription for TalkBack & tests
    IconButton(onClick = onClick) {
        Icon(imageVector = Icons.Default.Close, contentDescription = "Close dialog")
    }
}

// Prefer matching by visible text or accessible contentDescription; use testTag only as a fallback:
composeTestRule.onNodeWithText("Submit").performClick()
composeTestRule.onNodeWithContentDescription("Close dialog").performClick()
```
