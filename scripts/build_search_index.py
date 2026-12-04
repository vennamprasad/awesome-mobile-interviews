#!/usr/bin/env python3
"""Build a dependency-free searchable index for repository Markdown guides."""

import argparse
import json
import re
import sys
from pathlib import Path


SKIP_PARTS = {".git", ".kilo", ".agents", ".idea", ".docs", "audit", "node_modules"}


def markdown_files(root: Path):
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        yield path


def first_heading(text: str, path: Path) -> str:
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    for line in text.splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if match:
            heading = re.sub(r"[`*_]", "", match.group(1)).strip()
            if heading:
                return heading
    return path.stem.replace("_", " ").replace("-", " ")


def plain_text(text: str) -> str:
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"!?\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[*_~>|]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def category(path: Path) -> str:
    if len(path.parts) > 1:
        return path.parts[0]
    return "root"


def build_index(root: Path):
    root = root.resolve()
    entries = []
    for path in markdown_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        title = first_heading(text, path)
        summary = plain_text(text)
        entries.append({
            "title": title,
            "summary": summary[:500],
            "path": path.relative_to(root).as_posix(),
            "category": category(path.relative_to(root)),
        })
    return entries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--output", default="docs/search-index.json", help="JSON output path")
    parser.add_argument("--check", action="store_true", help="Compare without rewriting")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    output = root / args.output
    entries = build_index(root)
    rendered = json.dumps(entries, indent=2, ensure_ascii=False) + "\n"

    if args.check:
        if not output.is_file() or output.read_text(encoding="utf-8") != rendered:
            print(f"Search index is stale: {args.output}")
            print("Run scripts/build_search_index.py --output docs/search-index.json")
            return 1
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
    print(f"Search index contains {len(entries)} Markdown guides.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
