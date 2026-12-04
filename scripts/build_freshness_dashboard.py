#!/usr/bin/env python3
"""Generate or validate a Markdown content-freshness dashboard."""

import argparse
import re
import sys
from datetime import date
from pathlib import Path


SKIP_PARTS = {".git", ".kilo", ".agents", ".idea", ".docs", "audit", "node_modules"}
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
DEFAULT_DATE = date(2026, 12, 4)


def parse_metadata(text: str):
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


def markdown_files(root: Path):
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        yield path


def parse_date(value: str):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def build_dashboard(root: Path, today: date):
    root = root.resolve()
    rows = []
    missing = []
    stale = []
    counts = {}

    for path in markdown_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        fields = parse_metadata(text)
        if not fields:
            missing.append(path.relative_to(root).as_posix())
            continue

        status = fields.get("status", "unknown")
        source = fields.get("source", "unknown")
        owner = fields.get("owner", "unassigned")
        reviewed = parse_date(fields.get("last_reviewed", ""))
        counts[status] = counts.get(status, 0) + 1

        if reviewed is None:
            age = None
            state = "Unknown"
        else:
            age = (today - reviewed).days
            state = "Fresh" if age <= 180 else "Review due"
            if age > 180:
                stale.append(path.relative_to(root).as_posix())

        rows.append({
            "path": path.relative_to(root).as_posix(),
            "status": status,
            "source": source,
            "owner": owner,
            "reviewed": fields.get("last_reviewed", ""),
            "age": age,
            "state": state,
        })

    return rows, missing, stale, counts


def render_dashboard(rows, missing, stale, counts, today: date):
    lines = [
        "# Content Freshness Dashboard",
        "",
        f"**Generated:** {today.isoformat()}",
        "",
        "This dashboard reports Markdown guides that contain repository metadata. Guides without metadata are listed separately.",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "| :--- | ---: |",
        f"| Guides with metadata | {len(rows)} |",
        f"| Guides missing metadata | {len(missing)} |",
        f"| Guides due for review | {len(stale)} |",
        "",
        "## Status Counts",
        "",
        "| Status | Guides |",
        "| :--- | ---: |",
    ]
    for status in sorted(counts):
        lines.append(f"| {status} | {counts[status]} |")

    lines.extend(["", "## Guides Due for Review", ""])
    if stale:
        lines.extend(["| Guide | Status | Source | Owner | Last Reviewed |", "| :--- | :--- | :--- | :--- | :--- |"])
        stale_paths = set(stale)
        for row in rows:
            if row["path"] in stale_paths:
                lines.append(
                    f"| [{row['path']}]({root_relative_link(row['path'])}) "
                    f"| {row['status']} | {row['source']} | {row['owner']} | {row['reviewed']} |"
                )
    else:
        lines.append("No metadata-bearing guides are currently due for review.")

    lines.extend(["", "## Guides Missing Metadata", ""])
    if missing:
        lines.extend(["| Guide |", "| :--- |"])
        for path in missing[:500]:
            lines.append(f"| [{path}]({root_relative_link(path)}) |")
        if len(missing) > 500:
            lines.append(f"| ... and {len(missing) - 500} more |")
    else:
        lines.append("No Markdown guides are missing metadata.")

    lines.extend(["", "## Freshness Policy", "", "- Fresh: 180 days or fewer since review.", "- Review due: more than 180 days since review.", "- Unknown: no valid `last_reviewed` date.", "- Metadata-bearing guides should also keep `owner`, `status`, and `source` current.", ""])
    return "\n".join(lines)


def root_relative_link(path: str) -> str:
    return "../" + path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--output", default="docs/content-freshness.md")
    parser.add_argument("--today", default=None)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    today = date.fromisoformat(args.today) if args.today else DEFAULT_DATE
    rows, missing, stale, counts = build_dashboard(root, today)
    rendered = render_dashboard(rows, missing, stale, counts, today)
    output = root / args.output

    if args.check:
        if not output.is_file() or output.read_text(encoding="utf-8") != rendered:
            print(f"Freshness dashboard is stale: {args.output}")
            return 1
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
    print(f"Dashboard reports {len(rows)} metadata-bearing guides and {len(missing)} missing metadata.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
