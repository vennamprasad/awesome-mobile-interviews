# Copilot Repository Instructions

This repository is the Awesome Mobile Interviews and Engineering Handbook.

## Primary Goals

- Preserve accurate, practical, inclusive, and current mobile engineering content.
- Prefer content improvements over purely cosmetic changes.
- Keep handbook folders navigable with README indexes and relative links.
- Do not claim unverified company interview experiences or reproducible confidential/NDA-covered information.
- Preserve existing contributor work and make precise, directly related edits.

## Repository Layout

- `career/`: Career growth and engineering leadership.
- `engineering/`: Engineering disciplines, architecture, security, testing, AI, and platform internals.
- `platforms/`: Android, iOS, and cross-platform curricula.
- `interviews/`: Interview frameworks, L1 guides, practice, and company banks.
- `resources/`: Curated repositories and external learning resources.
- `scripts/`: Repository validation and synchronization scripts.
- `tests/`: Python unit tests.
- `.github/agents/`: Repository-specific audit agents.
- `.github/prompts/`: Repeatable audit and documentation prompts.

## Before Editing

1. Read the nearest README and relevant instructions.
2. Inspect neighboring guides for naming and presentation conventions.
3. Check for duplicate or conflicting content.
4. Preserve the repository's numbered-guide structure.
5. Distinguish verified facts, public conventions, and opinion.

## Validation

Run the applicable checks after Markdown or repository-structure changes:

```bash
python3 scripts/check_markdown_links.py
python3 scripts/check_company_bank_counts.py
python3 -m unittest discover -s tests
python3 scripts/sync_resources.py validate
```

Do not report validation success unless the commands actually pass.
