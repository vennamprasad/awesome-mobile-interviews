#!/usr/bin/env python3
"""Validate content metadata in company interview guides."""

import argparse
import re
import sys
from pathlib import Path


REQUIRED_FIELDS = (
    "title",
    "audience",
    "platform",
    "difficulty",
    "status",
    "source",
    "owner",
    "last_reviewed",
)

ALLOWED_STATUS = {
    "community-maintained",
    "public-report",
    "first-hand",
    "verified",
}

ALLOWED_SOURCE = {
    "community-preparation",
    "public-community",
    "first-hand",
    "official",
    "general",
}

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}

    fields = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"')
    return fields


def company_guides(root: Path):
    for category in ("product-based", "service-based"):
        yield from sorted((root / "interviews" / "company-banks" / category).glob("*/*.md"))


def validate(root: Path) -> list[str]:
    root = root.resolve()
    issues = []
    for guide in company_guides(root):
        fields = parse_frontmatter(guide.read_text(encoding="utf-8"))
        relative = guide.relative_to(root)
        if not fields:
            issues.append(f"{relative}: missing frontmatter")
            continue
        for field in REQUIRED_FIELDS:
            if field not in fields or not fields[field]:
                issues.append(f"{relative}: missing {field}")
        status = fields.get("status")
        if status and status not in ALLOWED_STATUS:
            issues.append(f"{relative}: invalid status '{status}'")
        source = fields.get("source")
        if source and source not in ALLOWED_SOURCE:
            issues.append(f"{relative}: invalid source '{source}'")
        date = fields.get("last_reviewed")
        if date and not DATE_RE.match(date):
            issues.append(f"{relative}: invalid last_reviewed '{date}'")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    args = parser.parse_args()

    issues = validate(Path(args.root))
    if issues:
        print("Content metadata validation failed:")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("Validated content metadata for all company interview guides.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
