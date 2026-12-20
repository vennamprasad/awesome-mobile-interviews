# 🍎 iOS Development Overview
> **Targeted for Beginners & Juniors**
> **Note:** History, Ecosystem, and Key Frameworks.

![iOS](https://img.shields.io/badge/Platform-iOS-lightgrey?style=for-the-badge&logo=apple&logoColor=white)

---

## 📖 Table of Contents
- [Q1. What comprises the iOS Ecosystem?](#q1-what-comprises-the-ios-ecosystem)
- [Q2. Distinguish between Cocoa and Cocoa Touch.](#q2-distinguish-between-cocoa-and-cocoa-touch)
- [Q3. Why Swift over Objective-C?](#q3-why-swift-over-objective-c)
- [Q4. What is the Human Interface Guidelines (HIG)?](#q4-what-is-the-human-interface-guidelines-hig)

---

### Q1. What comprises the iOS Ecosystem?

**Answer:**
- **Devices**: iPhone, iPad, Apple Watch (watchOS), Apple TV (tvOS), Vision Pro (visionOS).
- **OS Layers**:
    - **Cocoa Touch**: UI (UIKit, SwiftUI).
    - **Media**: Graphics, Audio, Video (AVFoundation, Core Graphics).
    - **Core Services**: Low-level features (Core Location, GCD, Core Data).
    - **Core OS**: Kernel, Drivers, Security (Bluetooth, LocalAuthentication).

### Q2. Distinguish between Cocoa and Cocoa Touch.

**Answer:**
- **Cocoa**: Frameworks for **macOS** (AppKit, Foundation).
- **Cocoa Touch**: Frameworks for **iOS** (UIKit, Foundation). Derived from Cocoa but optimized for touch interfaces.

### Q3. Why Swift over Objective-C?

**Answer:**
- **Safety**: Swift is type-safe and handles `nil` securely (Optionals).
- **Performance**: Faster execution (LLVM compiler optimization).
- **Modern Syntax**: Concise, readable, functional patterns (Map/Filter/Reduce).
- **Memory Management**: ARC automatically manages Swift class, actor, and closure references (value types don't need reference counting, and unsafe C pointers remain manual; Objective-C also adopted ARC in 2011).

### Q4. What is the Human Interface Guidelines (HIG)?

**Answer:**
Apple's "Bible" for design. It dictates how apps should look and feel to ensure a consistent user experience. It covers navigation, layout, typography, and interaction patterns (e.g., minimum touch target size of 44x44pt).
