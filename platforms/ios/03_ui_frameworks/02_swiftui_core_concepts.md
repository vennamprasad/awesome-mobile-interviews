# 🎨 SwiftUI Core Concepts
> **Targeted for iOS Developers**
> **Note:** Modifiers, Environment, and Layout.

![SwiftUI](https://img.shields.io/badge/Framework-SwiftUI-3399CC?style=for-the-badge&logo=swift&logoColor=white)

---

## 📖 Table of Contents
- [Q1. Why does Modifier order matter?](#q1-why-does-modifier-order-matter)
- [Q2. What is `@Environment`?](#q2-what-is-environment)
- [Q3. `ViewBuilder`?](#q3-viewbuilder)
- [Q4. Layout System in one sentence?](#q4-layout-system-in-one-sentence)

---

### Q1. Why does Modifier order matter?

**Answer:**
Modifiers wrap the view in a new View type.
```swift
Text("Hello")
    .padding()      // 1. Adds padding around text
    .background(.red) // 2. Adds red background around (text + padding)
```
vs
```swift
Text("Hello")
    .background(.red) // 1. Adds red background around text
    .padding()      // 2. Adds padding around (red background + text)
```
They produce different visual results.

### Q2. What is `@Environment`?

**Answer:**
A way to read system-provided values or injected dependencies.
- System: `.colorScheme` (Dark mode), `.locale`, `.dismiss` (replaces `.presentationMode`, deprecated in iOS 15).
- Injected: `@Observable` classes injected via `.environment(_:)` and read with `@Environment(MyType.self)` (iOS 17+), or legacy `ObservableObject` classes via `.environmentObject()`.

### Q3. `ViewBuilder`?

**Answer:**
A result builder that creates a constructed view from closures. It allows you to list multiple generic child views (e.g., in `VStack { ... }`) and combine them into a single `TupleView`.

### Q4. Layout System in one sentence?

**Answer:**
"Parent proposes a size, Child chooses its own size, Parent places the Child."
(Unlike UIKit where Parent often dictates the exact frame of the child).
