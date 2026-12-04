---
description: Android content, API, Kotlin, Compose, and Gradle conventions
applyTo:
  - 'platforms/android/**/*.md'
  - 'engineering/growth-and-internals/**/*.md'
  - 'interviews/**/*Android*.md'
---

# Android Content Instructions

- Prefer current Kotlin and Android API idioms.
- Clearly distinguish Jetpack APIs from platform APIs and third-party libraries.
- Use coroutines and Flow for asynchronous examples unless a legacy comparison is intentional.
- Qualify Compose and AndroidX version requirements.
- Use lifecycle-aware guidance for Activity, Fragment, ViewModel, WorkManager, and background work.
- Avoid commands or snippets that expose credentials or require private services.
- Include configuration-change, process-death, offline, accessibility, and test considerations where relevant.
