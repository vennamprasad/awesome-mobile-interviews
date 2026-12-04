#!/usr/bin/env python3
"""Report external HTTP links that cannot be reached or return a likely stale status."""

import argparse
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path


URL_RE = re.compile(r"https?://[^\s<>)\]]+", re.IGNORECASE)
SKIP_PARTS = {".git", ".kilo", ".agents", ".idea", "audit"}


def markdown_files(root: Path):
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        yield path


def external_urls(markdown: str):
    urls = set()
    for match in URL_RE.findall(markdown):
        url = match.rstrip(".,;:\"')")
        url = re.sub(r'[\"\'`]+$', "", url)
        if '"' in url or "'" in url or "<" in url or ">" in url:
            continue
        urls.add(url)
    return sorted(urls)


def check_url(url: str, timeout: float = 8.0):
    headers = {"User-Agent": "awesome-mobile-interviews-link-check/1.0"}
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.status
        except urllib.error.HTTPError as error:
            if error.code in (403, 405, 429):
                if method == "HEAD":
                    continue
                return error.code
            if method == "HEAD":
                continue
            return error.code
        except urllib.error.URLError as error:
            if method == "HEAD":
                continue
            return f"network-error: {error.reason}"
        except TimeoutError:
            if method == "HEAD":
                continue
            return "timeout"
    return "network-error"


def validate(root: Path, timeout: float = 8.0, max_links: int = 0):
    root = root.resolve()
    findings = []
    checked = 0
    for path in markdown_files(root):
        markdown = path.read_text(encoding="utf-8", errors="replace")
        for url in external_urls(markdown):
            if max_links and checked >= max_links:
                return checked, findings
            checked += 1
            status = check_url(url, timeout)
            if isinstance(status, int) and status < 400:
                continue
            findings.append((path.relative_to(root), url, status))
    return checked, findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--timeout", type=float, default=8.0)
    parser.add_argument("--max-links", type=int, default=0)
    args = parser.parse_args()

    checked, findings = validate(Path(args.root), args.timeout, args.max_links)
    print(f"Checked {checked} external Markdown URLs.")
    if findings:
        print("Potential external-link issues:")
        for path, url, status in findings:
            print(f"- {path}: {url} ({status})")
    else:
        print("No likely stale external links detected.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
