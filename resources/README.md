# 🌟 Curated Mobile Engineering Repositories & Essential Resources

> **A curated directory of open-source mobile repositories, app architectures, development tools, newsletters, engineering blogs, and podcasts for Android, iOS, Flutter, and React Native developers.**

---

![Resources Overview](../assets/overview_resources.png)

## 🧭 Resource Directory Navigation

```mermaid
graph TD
    Res[🌟 Curated Mobile Resources] --> And[1. Awesome Android Repos]
    Res --> iOS[2. Awesome iOS Repos]
    Res --> Cross[3. Cross-Platform Repos]
    Res --> Tool[4. System Design & Tooling Repos]
    Res --> Comm[5. Newsletters, Blogs & Podcasts]
    Res --> YT[6. YouTube & Video Learning]

    And --> A1[Production Architectures, UI Showcase, KMP & Dev Tools]
    iOS --> I1[SwiftUI Production Apps, TCA Showcases, Concurrency Tools]
    Cross --> C1[Full-Scale Flutter & React Native Production Codebases]
    Tool --> T1[Telemetry, Profiling, RASP Security & Binary Analyzers]
    Comm --> M1[Weekly Digests, Tech Blogs, & Podcast Episodes]
    YT --> Y1[MAD Skills, Philipp Lackner, Paul Hudson, ByteByteGo & Droidcon]
```

---

## 📑 Curated Resource Modules

| Module | Scope | Highlights |
|:---|:---|:---|
| **[📱 01. Awesome Android Repositories](./01-awesome-android-repos.md)** | Android & Kotlin | Now in Android, Tivi, CatchUp, Seal, LeakCanary, Coil, Arrow-KT, Compose Guard. |
| **[🍎 02. Awesome iOS Repositories](./02-awesome-ios-repos.md)** | iOS & Swift | Point-Free TCA, IceCubesApp, Pulse network logger, Kingfisher, SwiftLint, Nuke. |
| **[🌉 03. Awesome Cross-Platform Repositories](./03-awesome-cross-platform-repos.md)** | Flutter & React Native | Wonderous, AppFlowy, Bluesky Social, Expensify/App, Mattermost Mobile. |
| **[📐 04. System Design & Security Repositories](./04-mobile-system-design-and-tooling-repos.md)** | Infrastructure & Tooling | MobSF, OWASP MASTG, Frida-Mobile-Scripts, Emerge Tools, Matrix (Tencent). |
| **[🎙️ 05. Essential Newsletters, Blogs & Podcasts](./05-essential-newsletters-blogs-podcasts.md)** | Continuous Learning | Android Weekly, iOS Dev Weekly, SwiftLee, Uber/DoorDash/Meta Engineering Blogs, Fragmented Podcast. |
| **[📺 06. YouTube Channels & Video Learning](./06-essential-youtube-learning-resources.md)** | Video Learning & Talks | Android Developers, Apple WWDC, Philipp Lackner, Paul Hudson, Point-Free, ByteByteGo, Droidcon. |

---

## 💡 How to Use These Resources
* **Study Real Architectures:** Don't just read tutorials — clone production codebases (like *Now in Android*, *IceCubesApp*, or *Bluesky Social*) to see how multi-module dependency graphs, offline sync, and caching are wired in the real world.
* **Inspect Test Suites:** Examine how top teams write headless Compose/SwiftUI tests, mock network responses, and perform screenshot regression testing.
* **Stay Informed:** Use the newsletters and engineering blogs to follow platform and tooling changes; verify current versions and support details against official documentation before adopting a resource.

---

## 🏆 Curation & Maintenance Criteria

These are selection signals, not guarantees of quality or endorsement. Maintenance and compatibility can change, so check the upstream project and applicable platform documentation before use.
1. **🌟 Community context:** Stars, adoption, and contributor activity can help assess a project, but are not quality thresholds.
2. **⚡ Maintenance:** Prefer projects with recent releases or useful activity; verify their current support policy and toolchain compatibility upstream.
3. **🏛️ Practical examples:** Include projects that demonstrate reusable architecture, testing, state management, or offline behavior, while recognizing that examples serve different purposes.
4. **🚦 API status:** Check whether the APIs and libraries shown are supported for your platform and target versions; older examples may remain useful for migration or comparison.

> Last editorial review: 2026-12-04. This date tracks the wording and curation guidance, not a live revalidation of every linked repository.

---

## ⚡ How to Dynamically Add New Repositories

The entire resources directory is powered by a dynamic Python management engine and a single-source-of-truth catalog ([`resources/data/curated_repos.json`](./data/curated_repos.json)).

### 1. Using the CLI Tool:
```bash
# Add or update any repository dynamically (validates live against GitHub REST API):
python3 scripts/sync_resources.py add "owner/repo" \
  --category android \
  --section blueprints \
  --tech "Kotlin / Compose" \
  --desc "Short description of why mobile engineers should study it"
```

### 2. Validating the Catalog:
```bash
# Verify that all linked repositories are active and have no 404 dead links:
python3 scripts/sync_resources.py validate
```

### 3. Rebuilding Markdown Tables:
```bash
# Regenerates all markdown tables with live shields.io star badges:
python3 scripts/sync_resources.py build
```
