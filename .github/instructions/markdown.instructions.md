---
description: Repository conventions for reviewing and writing Markdown handbook content
applyTo: '**/*.md'
---

# Markdown Content Conventions

## Audience and Tone

- Write for mobile engineers across Android, iOS, Flutter, React Native, and cross-platform roles.
- Explain advanced topics without assuming a single stack.
- Distinguish established engineering practice from opinion or organization-specific policy.
- Avoid guaranteed outcomes, invented metrics, fear-based advice, and universal rules.
- Use inclusive, respectful, and legally cautious language.

## Structure

- Begin with a clear title and, for longer guides, a table of contents.
- Use numbered sequences for ordered learning tracks.
- Use concise tables for comparable choices and checklists.
- Put navigation links near the end of index pages.
- Keep a README index for folders containing multiple guides or subfolders.

## File Names and Links

- Match nearby file naming and numbering conventions.
- Use descriptive names and exact path casing.
- Use repository-relative Markdown links.
- Update direct parent and root indexes for new or moved guides.
- Prefer authoritative external sources over promotional or duplicated links.

## Technical Content

- Prefer modern APIs and state legacy behavior explicitly.
- Qualify platform-version and framework-version claims.
- Include trade-offs and failure modes.
- Add code only when it supports the explanation and is syntactically credible.
- Never add secrets, private keys, personal data, or production-only identifiers.

## Validation

```bash
python3 scripts/check_markdown_links.py
python3 scripts/check_company_bank_counts.py
python3 -m unittest discover -s tests
```
