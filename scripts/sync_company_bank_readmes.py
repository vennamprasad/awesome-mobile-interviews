#!/usr/bin/env python3
"""Build or validate complete company-bank directory tables."""

import argparse
import re
import sys
from pathlib import Path


START_MARKER = "<!-- company-directory:start -->"
END_MARKER = "<!-- company-directory:end -->"


def display_name(folder: Path) -> str:
    mapping = {
        "Albertsons": "Albertsons",
        "DAZN": "DAZN",
        "JPMorgan": "JPMorgan",
        "LTM": "LTM",
        "MongoDB": "MongoDB",
        "PhonePe": "PhonePe",
        "TCS": "TCS",
        "Tata_Neu": "Tata Neu",
        "Tech_Mahindra": "Tech Mahindra",
        "UST": "UST",
    }
    return mapping.get(folder.name, folder.name.replace("_", " "))


def company_rows(category_dir: Path):
    rows = []
    for folder in sorted(category_dir.iterdir(), key=lambda path: path.name.lower()):
        if not folder.is_dir():
            continue
        guides = sorted(folder.glob("*.md"))
        if not guides:
            continue
        guide = guides[0]
        rows.append((display_name(folder), folder.name, guide.name))
    return rows


def build_table(rows):
    if not rows:
        return ""
    output = [
        "| Company | Guide |",
        "| :--- | :--- |",
    ]
    for name, folder, guide in rows:
        output.append(f"| **{name}** | [{guide}](./{folder}/{guide}) |")
    return "\n".join(output)


def replace_directory(text: str, table: str):
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{table}\n{END_MARKER}"
    if pattern.search(text):
        return pattern.sub(replacement, text, count=1)
    return text


def sync(root: Path, write: bool) -> list[str]:
    root = root.resolve()
    issues = []
    for category in ("product-based", "service-based"):
        source = root / "interviews" / "company-banks" / category / "README.md"
        if not source.is_file():
            issues.append(f"{source.relative_to(root)}: file is missing")
            continue
        text = source.read_text(encoding="utf-8")
        table = build_table(company_rows(source.parent))
        if START_MARKER not in text or END_MARKER not in text:
            issues.append(f"{source.relative_to(root)}: company-directory markers are missing")
            continue
        updated = replace_directory(text, table)
        if updated != text:
            if write:
                source.write_text(updated, encoding="utf-8")
            else:
                issues.append(f"{source.relative_to(root)}: company directory is stale")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--write", action="store_true", help="Write generated directory tables")
    args = parser.parse_args()

    issues = sync(Path(args.root), args.write)
    if issues:
        print("Company directory synchronization failed:")
        for issue in issues:
            print(f"- {issue}")
        if not args.write:
            print("Run scripts/sync_company_bank_readmes.py --write to refresh.")
        return 1

    action = "Updated" if args.write else "Validated"
    print(f"{action} complete company-bank directories.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
