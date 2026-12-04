#!/usr/bin/env python3
"""Validate or refresh the company-bank counts displayed in README files."""

import argparse
import re
import sys
from pathlib import Path


START_MARKER = "<!-- company-bank-counts:start -->"
END_MARKER = "<!-- company-bank-counts:end -->"
CATEGORIES = {
    "product": Path("interviews/company-banks/product-based"),
    "service": Path("interviews/company-banks/service-based"),
}


def company_bank_folders(category: Path):
    return sorted(
        folder
        for folder in category.iterdir()
        if folder.is_dir() and any(guide.is_file() for guide in folder.glob("*.md"))
    )


def inventory_counts(root: Path):
    return {
        category: len(company_bank_folders(root / path))
        for category, path in CATEGORIES.items()
    }


def expected_blocks(counts):
    product = counts["product"]
    service = counts["service"]
    total = product + service
    return {
        Path("README.md"): (
            f"**{total} company-bank entries**: {product} product-based and "
            f"{service} service-based. Each direct company-guide folder counts "
            "once; a guide listed in both categories would count as two entries."
        ),
        Path("interviews/README.md"): (
            f"**{total} company-bank entries**: {product} product-based and "
            f"{service} service-based. Each direct company-guide folder counts "
            "once; a guide listed in both categories would count as two entries."
        ),
        Path("ROADMAP.md"): (
            f"**{total} company-bank entries**: {product} product-based and "
            f"{service} service-based. Each direct company-guide folder counts "
            "once; a guide listed in both categories would count as two entries."
        ),
        Path("interviews/company-banks/product-based/README.md"): (
            f"**{product} product-based company guides** (one per direct guide folder)."
        ),
        Path("interviews/company-banks/service-based/README.md"): (
            f"**{service} service-based company guides** (one per direct guide folder)."
        ),
    }


def replace_count_block(text: str, body: str):
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{body}\n{END_MARKER}"
    if not pattern.search(text):
        return text, False
    return pattern.sub(replacement, text, count=1), True


def validate(root: Path):
    root = root.resolve()
    counts = inventory_counts(root)
    issues = []
    for path, expected in expected_blocks(counts).items():
        source = root / path
        if not source.is_file():
            issues.append(f"{path}: file is missing")
            continue
        text = source.read_text(encoding="utf-8")
        updated, found = replace_count_block(text, expected)
        if not found:
            issues.append(f"{path}: count markers are missing")
        elif updated != text:
            issues.append(f"{path}: displayed company-bank count is stale")
    return counts, issues


def update_count_blocks(root: Path):
    root = root.resolve()
    counts = inventory_counts(root)
    issues = []
    for path, expected in expected_blocks(counts).items():
        source = root / path
        if not source.is_file():
            issues.append(f"{path}: file is missing")
            continue
        text = source.read_text(encoding="utf-8")
        updated, found = replace_count_block(text, expected)
        if not found:
            issues.append(f"{path}: count markers are missing")
        elif updated != text:
            source.write_text(updated, encoding="utf-8")
    return counts, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Repository root (default: current directory)",
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="Refresh the marked count summaries from the company-bank folders",
    )
    args = parser.parse_args()

    if args.write:
        counts, issues = update_count_blocks(Path(args.root))
    else:
        counts, issues = validate(Path(args.root))

    if issues:
        print("Company-bank count check failed:")
        for issue in issues:
            print(f"- {issue}")
        if not args.write:
            print("Run scripts/check_company_bank_counts.py --write after reviewing the inventory.")
        return 1

    total = counts["product"] + counts["service"]
    action = "Updated" if args.write else "Validated"
    print(
        f"{action} {total} company-bank entries "
        f"({counts['product']} product-based, {counts['service']} service-based)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())