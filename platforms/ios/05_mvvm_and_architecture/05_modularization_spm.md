# 📦 Modularization
> **Targeted for Senior iOS Developers**
> **Note:** SPM, Frameworks, and Build Times.

![Modularization](https://img.shields.io/badge/Architecture-Modules-brown?style=for-the-badge&logo=apple&logoColor=white)

---

## 📖 Table of Contents
- [Q1. What is Modularization?](#q1-what-is-modularization)
- [Q2. Why Modularize?](#q2-why-modularize)
- [Q3. Static vs Dynamic Frameworks?](#q3-static-vs-dynamic-frameworks)
- [Q4. Common Pitfalls?](#q4-common-pitfalls)

---

### Q1. What is Modularization?

**Answer:**
Breaking a large app (Monolith) into smaller, independent frameworks or packages (Modules).
- **Core**: Networking, Utilities, Extensions.
- **UI**: Design System.
- **Features**: Home, Profile, Login (depend on Core & UI).
- **App**: Thin glue layer connecting Features.

### Q2. Why Modularize?

**Answer:**
1.  **Build Times**: Changing code in "Home" doesn't require recompiling "Profile". Swift Package Manager (SPM) caches built modules.
2.  **Code Ownership**: Team A owns "Home", Team B owns "Profile". Clear boundaries.
3.  **Reusability**: "Core" module can be shared between the iOS App and an App Clip or Watch App.

### Q3. Static vs Dynamic Frameworks?

**Answer:**
- **Static Libraries (`.a`)**: Code is copied into the executable at link time. Faster launch and enables dead-code stripping, at the cost of a larger main binary.
- **Dynamic Frameworks (`.dylib`/`.framework`)**: Loaded at runtime. Slower launch due to dyld overhead, and only reduces overall bundle size when shared across targets (e.g., main app + Widget/App Extension).
- **Mergeable Libraries** (Xcode 15+): Built as dynamic libraries in Debug (fast incremental linking/Previews) and merged statically into the app binary in Release.
**Recommendation**: Use Static Libraries or Mergeable Libraries for internal modules to minimize launch time.

### Q4. Common Pitfalls?

**Answer:**
- **Circular Dependencies**: Module A imports B, B imports A. (Compiler Error).
- **Complexity**: Setting up the graph requires overhead.
