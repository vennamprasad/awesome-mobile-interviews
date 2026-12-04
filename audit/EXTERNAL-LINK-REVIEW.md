# External Link Review

**Review date:** 2026-12-04

## Scope

An external-link extractor was run on repository Markdown files with HEAD/GET fallback and bounded limits. The check is advisory and does not prove every link is current; it identifies likely stale or malformed URLs for follow-up.

## Confirmed Issues

| URL | Finding | Action |
| :--- | :--- | :--- |
| `https://github.com/vennamprasad/awesome-mobile-interviews/stargazers` | HTTP 404 | Replaced with the canonical repository URL |

## Review Policy

- Retry with GET if HEAD returns 403, 405, or 429.
- Run external checks in advisory mode until repeated failures are confirmed.
- Separate repository, documentation, careers, and third-party product URLs.
- Do not remove a link solely from one network reset or bot-protected 403.
- Record official-source and last-checked dates for changed links.

## Remaining Work

The repository contains 729 or more external Markdown links. A complete review should be performed in batches by category:

1. Official platform documentation.
2. Careers and company URLs.
3. Curated resource repositories.
4. Newsletters and blogs.
5. Product and SDK documentation.
