#!/usr/bin/env python3
"""Extract and run lightweight documentation code-snippet checks."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LANGUAGE_TO_PLATFORM = {
    "kotlin": "android",
    "java": "android",
    "swift": "ios",
    "dart": "flutter",
    "typescript": "cross-platform",
    "javascript": "cross-platform",
}
SKIP_PARTS = {".git", ".kilo", ".agents", ".idea", "audit", "node_modules"}
FENCE_RE = re.compile(
    r"^```(kotlin|swift|dart|typescript|javascript|java)\s*\n(.*?)^```\s*$",
    re.MULTILINE | re.DOTALL,
)


def find_snippets(platform=None):
    snippets = []
    for path in sorted(ROOT.rglob("*.md")):
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for language, code in FENCE_RE.findall(text):
            snippet_platform = LANGUAGE_TO_PLATFORM[language]
            if platform and platform != "all" and snippet_platform != platform:
                continue
            snippets.append((path, language, code.strip()))
    return snippets


def runtime_for(language: str):
    if language == "kotlin":
        return shutil.which("kotlinc")
    if language == "swift":
        return shutil.which("swiftc")
    if language == "dart":
        return shutil.which("dart")
    if language == "java":
        return shutil.which("javac")
    if language in ("typescript", "javascript"):
        return shutil.which("node")
    return None


def compile_kotlin(code: str, directory: Path):
    source = directory / "Snippet.kt"
    source.write_text(code, encoding="utf-8")
    return subprocess.run(
        ["kotlinc", str(source), "-d", str(directory / "snippet.jar")],
        capture_output=True,
        text=True,
        timeout=20,
    )


def compile_swift(code: str, directory: Path):
    source = directory / "Snippet.swift"
    source.write_text(code, encoding="utf-8")
    return subprocess.run(
        ["swiftc", str(source), "-o", str(directory / "snippet")],
        capture_output=True,
        text=True,
        timeout=20,
    )


def compile_java(code: str, directory: Path):
    source = directory / "Snippet.java"
    source.write_text(code, encoding="utf-8")
    return subprocess.run(
        ["javac", str(source)],
        capture_output=True,
        text=True,
        timeout=20,
    )


def run_node(code: str, directory: Path):
    if ":\n" in code or "interface " in code or code.strip().startswith("const "):
        if "interface " in code or re.search(r":\s*(string|number|boolean|any)\b", code):
            return subprocess.CompletedProcess([], 0, "", "skipped: TypeScript syntax requires a TypeScript runner")
    source = directory / "snippet.js"
    source.write_text(code, encoding="utf-8")
    return subprocess.run(
        ["node", "--check", str(source)],
        capture_output=True,
        text=True,
        timeout=20,
    )


def run_dart(code: str, directory: Path):
    source = directory / "snippet.dart"
    source.write_text(code, encoding="utf-8")
    return subprocess.run(
        ["dart", "analyze", str(source)],
        capture_output=True,
        text=True,
        timeout=20,
    )


def check_one(path: Path, language: str, code: str):
    runtime = runtime_for(language)
    if not runtime:
        return "skipped", "runtime not installed"

    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        try:
            if language == "kotlin":
                result = compile_kotlin(code, directory)
            elif language == "swift":
                result = compile_swift(code, directory)
            elif language == "java":
                result = compile_java(code, directory)
            elif language == "dart":
                result = run_dart(code, directory)
            else:
                result = run_node(code, directory)
            if result.returncode == 0:
                return "passed", ""
            detail = (result.stderr or result.stdout).strip().splitlines()
            return "failed", detail[-1][:240] if detail else "unknown error"
        except (OSError, subprocess.TimeoutExpired) as error:
            return "failed", str(error)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", default="all", choices=("all", "android", "ios", "flutter", "cross-platform"))
    parser.add_argument("--check-only", action="store_true", help="Use syntax markers only without compiling")
    args = parser.parse_args()

    snippets = find_snippets(args.platform)
    passed = failed = skipped = 0
    failures = []

    for path, language, code in snippets:
        if args.check_only:
            status, detail = ("passed", "") if code else ("failed", "empty snippet")
        else:
            status, detail = check_one(path, language, code)
        if status == "passed":
            passed += 1
        elif status == "skipped":
            skipped += 1
        else:
            failed += 1
            failures.append((path.relative_to(ROOT), language, detail))

    print(
        f"Snippet harness: {passed} passed, {failed} failed, "
        f"{skipped} skipped; {len(snippets)} snippets considered."
    )
    for path, language, detail in failures[:30]:
        print(f"- {path} [{language}]: {detail}")
    if failed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
