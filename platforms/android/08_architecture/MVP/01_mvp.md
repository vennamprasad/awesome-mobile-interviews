# 🏛️ MVP Architecture Interview Guide (Legacy Reference)
> **Historical Reference — Targeted for Engineers Maintaining or Migrating Pre-Compose XML Codebases**

![MVP](https://img.shields.io/badge/Architecture-MVP-blue?style=for-the-badge)
![Android](https://img.shields.io/badge/Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)

---

## ✅ What is MVP?

**MVP (Model-View-Presenter)** is a design pattern that decouples presentation logic from the UI. It was historically widely used in legacy Android applications with XML-based Views (pre-Jetpack Compose and ViewModel).

It improves testability and code organization by decoupling UI from business logic.

---

## 🔄 Flow Overview
User interacts with View
↓
View forwards input to Presenter
↓
Presenter processes logic, updates Model
↓
Model returns data to Presenter
↓
Presenter updates the View

---

## 🧩 Components of MVP

| Component     | Responsibility                                                                  |
|---------------|---------------------------------------------------------------------------------|
| **Model**     | Handles business logic, data operations, API calls, and database interactions.  |
| **View**      | Interface representing the UI (Activity/Fragment or custom View).               |
| **Presenter** | Acts as a middleman. Fetches data from the Model and updates the View.          |

---

## 📱 Example (Login Flow)

1. **User** enters email/password → `View` sends data to `Presenter`
2. **Presenter** validates input, requests login from `Model`
3. **Model** returns success or failure
4. **Presenter** tells `View` to show result (e.g., success message or error)

---

## ✅ Benefits

- **Improved testability**: Business logic is in Presenter, which can be unit tested easily.
- **Separation of concerns**: Clear boundaries between UI and logic.
- **Reusable View and Presenter contracts**: Easier to swap UI components.

---

## ⚠️ Drawbacks

- Can lead to **boilerplate code**, especially with large View interfaces.
- The **Presenter** can become large if not well-structured (known as "God class").
- Manual **View-to-Presenter** binding can be tedious.

---

## 🔄 Comparison with MVC & MVVM & MVI

| Pattern | Data Flow            | State Type   | Testability | Common Use Case          |
|--------|----------------------|--------------|-------------|---------------------------|
| MVC    | Bidirectional         | Mutable      | Medium      | Legacy systems/web        |
| MVP    | View ↔ Presenter → Model | Mutable | Good        | Legacy XML Android (pre-Compose) |
| MVVM   | Unidirectional (`ViewModel` + `StateFlow`) | Usually Immutable `UiState` | Very Good   | Modern Android (Compose & XML) |
| MVI    | Intent → Model → ViewState → View | Immutable | Excellent | Jetpack Compose/Redux    |

---

## 🛠️ Sample Interface Contracts

```kotlin
// View
interface LoginView {
    fun showLoading()
    fun hideLoading()
    fun showError(message: String)
    fun navigateToHome()
}

// Presenter (must attach/detach View to prevent memory leaks & NPEs)
interface LoginPresenter {
    fun attachView(view: LoginView)
    fun detachView()
    fun onLoginClicked(email: String, password: String)
}
```

### ⚠️ Lifecycle & Memory Leak Trap in MVP
Unlike Jetpack `ViewModel`, an MVP `Presenter` is **not lifecycle-aware**. If a network callback finishes after `Activity.onDestroy()` and calls a strong `view` reference, it leaks the `Activity` (or crashes on detached Views). Always clear the `view` reference and cancel pending coroutines/disposables in `detachView()` (called from `onDestroy()` / `onDestroyView()`).
