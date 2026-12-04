#!/usr/bin/env python3
"""Perform lightweight Mermaid block validation for repository Markdown files."""

import argparse
import re
import sys
from pathlib import Path


SKIP_PARTS = {".git", ".kilo", ".agents", ".idea", "audit"}
SUPPORTED_HEADERS = (
    "graph ",
    "flowchart ",
    "sequenceDiagram",
    "stateDiagram",
    "stateDiagram-v2",
    "classDiagram",
    "erDiagram",
    "xychart",
)


def extract_blocks(markdown: str):
    pattern = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
    return [match.group(1).strip() for match in pattern.finditer(markdown)]


def validate(root: Path):
    root = root.resolve()
    checked = 0
    issues = []
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for index, block in enumerate(extract_blocks(text), 1):
            checked += 1
            if not block:
                issues.append((path.relative_to(root), index, "empty diagram"))
                continue
            header = block.splitlines()[0].strip()
            if not header.startswith(SUPPORTED_HEADERS):
                issues.append((
                    path.relative_to(root),
                    index,
                    f"unsupported or malformed header '{header}'",
                ))
    return checked, issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    args = parser.parse_args()

    checked, issues = validate(Path(args.root))
    print(f"Checked {checked} Mermaid blocks.")
    if issues:
        print("Mermaid validation issues:")
        for path, index, issue in issues:
            print(f"- {path} block {index}: {issue}")
        return 1

    print("No likely Mermaid syntax-header issues found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
