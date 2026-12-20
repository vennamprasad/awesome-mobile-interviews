## **Testing & Accessibility Semantics**

### 32. How to test Compose UI (`createComposeRule` & `createAndroidComposeRule`)?

**Answer:**
- **`createComposeRule()`** supplies a default Android host for isolated content. Include `ui-test-junit4` in the Android test configuration and `ui-test-manifest` in the debug configuration for the default host.
- **`createAndroidComposeRule<MainActivity>()`** launches the named Activity. Use it when the test needs that Activity. Hilt tests also require Hilt test setup.

These JUnit 4 excerpts use the `androidx.compose.ui.test.junit4.v2` factories available in Compose UI 1.11+. For earlier versions use the original `androidx.compose.ui.test.junit4` factories. Assume the app’s `LoginScreen` exposes fields labeled Email and Password and invokes a no-argument `onLogin` after valid input. This checks the UI callback only.

```kotlin
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.material3.Text
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput
import org.junit.Rule
import org.junit.Test

class LoginScreenTest {
    @get:Rule
    val composeTestRule = createComposeRule()

    @Test
    fun login_validInput_displaysWelcome() {
        composeTestRule.setContent {
            MyAppTheme {
                var submitted by remember { mutableStateOf(false) }
                if (submitted) {
                    Text("Welcome!")
                } else {
                    LoginScreen(onLogin = { submitted = true })
                }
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

### 33. How to test ViewModels, Animations (`mainClock`), and State Restoration?

**Answer:**

1. **Inject a fake repository.** These test methods belong inside a JUnit class with the rule from question 32. Use the [lesson 08 ViewModel](./08_ViewModel_Integration.md) and an app-defined `FakeHomeRepository` whose `observeHome()` emits one list and completes. Import `androidx.lifecycle.viewmodel.viewModelFactory`, `androidx.lifecycle.viewmodel.initializer`, `androidx.lifecycle.viewmodel.compose.viewModel`, `androidx.lifecycle.compose.collectAsStateWithLifecycle` and `androidx.compose.ui.test.onAllNodesWithText`. This test renders the emitted state directly.
```kotlin
@Test
fun home_emitsSuccessFromFakeRepository() {
    val factory = viewModelFactory {
        initializer { HomeViewModel(FakeHomeRepository()) }
    }
    composeTestRule.setContent {
        val home = viewModel<HomeViewModel>(factory = factory)
        val state by home.uiState.collectAsStateWithLifecycle()
        if (state is HomeUiState.Success) Text("Data loaded")
    }
    composeTestRule.waitUntil(timeoutMillis = 5_000) {
        composeTestRule.onAllNodesWithText("Data loaded").fetchSemanticsNodes().isNotEmpty()
    }
    composeTestRule.onNodeWithText("Data loaded").assertIsDisplayed()
}
```

2. **Testing State Restoration (`StateRestorationTester`):**
Use `androidx.compose.ui.test.junit4.StateRestorationTester` to emulate saving and restoring local UI state. This does not exercise Activity recreation, ViewModel restoration or actual process death.
```kotlin
@Test
fun counter_survivesRestoration() {
    val tester = StateRestorationTester(composeTestRule)
    tester.setContent {
        var count by androidx.compose.runtime.saveable.rememberSaveable { mutableStateOf(0) }
        androidx.compose.foundation.layout.Column {
            androidx.compose.material3.Button(onClick = { count++ }) {
                Text("Increment")
            }
            Text("Count: $count")
        }
    }

    composeTestRule.onNodeWithText("Increment").performClick()
    tester.emulateSavedInstanceStateRestore()

    composeTestRule.onNodeWithText("Count: 1").assertIsDisplayed()
}
```

3. **Controlling Animation Clocks (`mainClock`):**
Set `composeTestRule.mainClock.autoAdvance = false` before triggering the animation. Advance the clock in steps with `advanceTimeByFrame()` or `advanceTimeBy(milliseconds)`. On Android the clock does not drive platform measure and draw passes. Call `waitForIdle()` before capturing rendered output.

4. **JVM Screenshot Testing:** Tools like **Roborazzi**, **Paparazzi**, and **Compose Preview Screenshot Testing** render `@Preview` composables on the JVM to catch visual regressions in CI without an emulator. *(See also [Jetpack Compose UI Testing & Semantics Architecture](../../../engineering/testing/02_jetpack_compose_ui_testing.md).)*

---

### 34. How do Semantics work for Testing & Accessibility?

**Answer:**
Compose exposes merged and unmerged semantics trees. Tests use the merged tree by default. Accessibility services consume the unmerged tree and apply their own merging logic.
- Prefer meaningful text and descriptions for actions. Use `testTag` when needed. Check accessibility separately, including announcements, focus order and touch targets.
- A `Button` normally merges its label. Use `useUnmergedTree = true` when inspecting individual descendants. A child with its own merging behavior can remain separate.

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

```

Inside the rule-owning test class, import `androidx.compose.ui.test.onNodeWithContentDescription` and add this method.

```kotlin
@Test
fun controls_invokeTheirCallbacks() {
    var submitted = false
    var closed = false
    composeTestRule.setContent {
        androidx.compose.foundation.layout.Column {
            SubmitButton { submitted = true }
            CloseIconButton { closed = true }
        }
    }
    composeTestRule.onNodeWithText("Submit").performClick()
    composeTestRule.onNodeWithContentDescription("Close dialog").performClick()
    composeTestRule.runOnIdle {
        org.junit.Assert.assertTrue(submitted && closed)
    }
}
```
