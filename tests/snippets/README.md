# Documentation Snippet Harness

This harness provides lightweight, dependency-free checks for small examples in handbook guides.

It does not compile Android SDK UI or iOS frameworks. Use the platform-specific CI jobs or local IDEs for framework builds.

## Supported checks

- Python structural extraction from Markdown code fences.
- Kotlin snippets through `kotlinc` when available.
- Swift snippets through `swiftc` when available.
- Dart snippets through `dart` when available.
- JavaScript/TypeScript snippets through Node.js.
- Java snippets through `javac` when available.

## Usage

```bash
python3 tests/snippets/check_snippets.py
python3 tests/snippets/check_snippets.py --platform kotlin
python3 tests/snippets/check_snippets.py --check-only
```

Missing runtimes are reported as skipped, not silently treated as successful compilation.
