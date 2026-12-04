#!/usr/bin/env python3
"""Report near-duplicate Markdown content in repository handbook folders."""

import argparse
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path


SKIP_PARTS = {".git", ".kilo", ".agents", ".idea", "audit"}


def markdown_files(root: Path):
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_PARTS or part.startswith("__pycache__") for part in path.parts):
            continue
        yield path


def normalized_text(text: str) -> str:
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r" \1 ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return " ".join(text.split())


def find_duplicates(root: Path, threshold: float = 0.92):
    root = root.resolve()
    documents = []
    for path in markdown_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        normalized = normalized_text(text)
        if len(normalized) >= 120:
            documents.append((path, normalized))

    duplicates = []
    exact_groups = {}
    for path, text in documents:
        exact_groups.setdefault(text, []).append(path)
    for paths in exact_groups.values():
        for index, left in enumerate(paths):
            for right in paths[index + 1:]:
                duplicates.append((
                    left.relative_to(root),
                    right.relative_to(root),
                    1.0,
                ))

    reported = set(
        tuple(sorted((str(left), str(right))))
        for left, right, _ in duplicates
    )
    for index, (left, left_text) in enumerate(documents):
        left_len = len(left_text)
        left_parent = left.parent
        if left_len < 300:
            continue
        for right, right_text in documents[index + 1:]:
            if right.parent != left_parent:
                continue
            right_len = len(right_text)
            if not right_len or abs(left_len - right_len) / max(left_len, right_len) > 0.08:
                continue
            ratio = SequenceMatcher(None, left_text, right_text).ratio()
            if ratio >= threshold:
                pair = tuple(sorted((str(left.relative_to(root)), str(right.relative_to(root)))))
                if pair not in reported:
                    duplicates.append((
                        left.relative_to(root),
                        right.relative_to(root),
                        round(ratio, 3),
                    ))
    return sorted(duplicates, key=lambda item: (-item[2], str(item[0]), str(item[1])))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--threshold", type=float, default=0.92)
    parser.add_argument("--max-results", type=int, default=50)
    args = parser.parse_args()

    duplicates = find_duplicates(Path(args.root), args.threshold)
    print(f"Found {len(duplicates)} near-duplicate Markdown pairs.")
    for left, right, ratio in duplicates[:args.max_results]:
        print(f"- {ratio:.3f}: {left} <-> {right}")
    if len(duplicates) > args.max_results:
        print(f"... and {len(duplicates) - args.max_results} more")
    return 0


if __name__ == "__main__":
    sys.exit(main())
