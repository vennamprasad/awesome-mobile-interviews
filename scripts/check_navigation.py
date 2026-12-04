#!/usr/bin/env python3
"""Check README navigation coverage for repository content folders."""

import argparse
import sys
from pathlib import Path


SKIP_PARTS = {".git", ".kilo", ".agents", ".idea", ".docs", "audit"}
ROOTS = ("career", "engineering", "interviews", "platforms", "resources")


def validate(root: Path) -> list[str]:
    root = root.resolve()
    issues = []
    for root_name in ROOTS:
        base = root / root_name
        if not base.is_dir():
            continue
        for directory in sorted(base.rglob("*")):
            if not directory.is_dir():
                continue
            if any(part in SKIP_PARTS for part in directory.relative_to(root).parts):
                continue
            relative = directory.relative_to(root)
            if (
                len(relative.parts) >= 4
                and relative.parts[:3] == ("interviews", "company-banks", "product-based")
            ) or (
                len(relative.parts) >= 4
                and relative.parts[:3] == ("interviews", "company-banks", "service-based")
            ):
                continue
            subdirectories = [
                child for child in directory.iterdir()
                if child.is_dir() and not child.name.startswith(".")
            ]
            markdown_files = [
                child for child in directory.iterdir()
                if child.is_file() and child.suffix.lower() == ".md"
            ]
            if markdown_files and not (directory / "README.md").exists():
                issues.append(str(relative))
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    args = parser.parse_args()

    issues = validate(Path(args.root))
    if issues:
        print("Navigation README coverage issues:")
        for issue in issues:
            print(f"- {issue}: missing README.md")
        return 1

    print("Navigation README coverage validated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
