#!/usr/bin/env python3
"""Validate local links and relative images in repository Markdown files."""

import argparse
import os
import re
import sys
import urllib.parse
from pathlib import Path


LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+(?:\s+['\"][^)]*['\"])?|[^)]*)\)")


def markdown_files(root: Path):
    return sorted(
        path
        for path in root.rglob("*.md")
        if ".git" not in path.parts
        and not any(part.startswith(".") and part != "." for part in path.relative_to(root).parts)
    )


def strip_fenced_code(text: str) -> str:
    lines = []
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^\s*(`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append(line)
    return "\n".join(lines)


def extract_targets(markdown: str):
    text = strip_fenced_code(markdown)
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]
        target = target.split(None, 1)[0]
        yield target

    for line in text.splitlines():
        match = re.match(r"^\s*\[[^\]]+\]:\s*(?:<([^>]+)>|(\S+))", line)
        if match:
            yield match.group(1) or match.group(2)


def has_exact_path_case(root: Path, candidate: Path) -> bool:
    candidate = Path(os.path.normpath(str(candidate)))
    try:
        relative = candidate.relative_to(root)
    except ValueError:
        return False

    current = root
    for part in relative.parts:
        if part in ("", "."):
            continue
        try:
            if not any(entry.name == part for entry in current.iterdir()):
                return False
        except OSError:
            return False
        current /= part
    return current.exists()


def validate(root: Path):
    root = root.resolve()
    broken = []
    checked = 0

    for source in markdown_files(root):
        markdown = source.read_text(encoding="utf-8")
        for raw_target in extract_targets(markdown):
            target = urllib.parse.unquote(raw_target)
            if not target or target.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
                continue

            path_part, fragment = target.partition("#")[::2]
            if not path_part:
                candidate = source
                destination = source
            else:
                candidate = Path(os.path.normpath(str(source.parent / path_part)))
                destination = candidate.resolve()
                try:
                    destination.relative_to(root)
                except ValueError:
                    broken.append((source, raw_target, "link leaves the repository"))
                    continue

            checked += 1
            if not destination.exists():
                broken.append((source, raw_target, "target does not exist"))
                continue
            if not has_exact_path_case(root, candidate):
                broken.append((source, raw_target, "path casing does not match"))

    return checked, broken


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Repository root to validate (default: current directory)",
    )
    args = parser.parse_args()

    checked, broken = validate(Path(args.root))
    print(f"Checked {checked} local Markdown links.")
    if broken:
        print(f"Found {len(broken)} broken links:")
        for source, target, reason in broken:
            print(f"- {source.relative_to(Path(args.root).resolve())}: {target} ({reason})")
        return 1

    print("No broken local Markdown links found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
