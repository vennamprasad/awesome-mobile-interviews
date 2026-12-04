# Repository Inventory

**Audit date:** 2026-12-04

## Scope

The audit inventories repository content while excluding `.git/`, `.kilo/`, `.agents/`, `.idea/`, and local generated state. The worktree was already modified on the audit branch; no pre-existing file was modified or deleted as part of this audit.

## Baseline Statistics

| Metric | Observed |
| :--- | ---: |
| Markdown files | 645 |
| Estimated total repository files outside local/generated directories | 676 |
| Top-level interview files | 221 |
| Top-level platform files | 199 |
| Top-level engineering files | 181 |
| Career files | 13 |
| Resource files | 8 |
| GitHub configuration files | 20 |
| Company-bank entries | 210 |
| Product-based company guides | 161 |
| Service-based company guides | 49 |
| Local Markdown links checked | 3,888 |
| External Markdown links found | 729 |
| Mermaid blocks inventoried | 122 |
| Unit tests at audit baseline | 14 |

## Directory Structure

```text
career/
engineering/
  ai/
  algorithms/
  backend-and-cloud/
  design-patterns/
  emerging-tech/
  growth-and-internals/
  python/
  security/
  system-design/
  testing/
  tools-and-devops/
interviews/
  practice/
  product-based/
  service-based/
platforms/
  android/
  ios/
  cross-platform/
resources/
.github/
scripts/
tests/
assets/
.docs/
```

## File Categorization

### Root Documentation

- `README.md`
- `CONTRIBUTING.md`
- `ROADMAP.md`
- `SECURITY.md`
- `CODE_OF_CONDUCT.md`
- `LICENSE`
- `SPONSORSHIP.md`

### Career

The career area contains 13 Markdown files across:

- `career/career-growth/`
- `career/leadership/`

### Engineering

Engineering is the broadest learning area and includes 179 Markdown files across AI, algorithms, backend/cloud, design patterns, emerging technology, platform internals, Python, security, system design, testing, and tooling.

### Platforms

The platform area contains Android, iOS, and cross-platform tracks. Android and iOS use numbered curricula and nested subject folders.

### Interviews

The interview area contains platform L1 guides, a master framework, job-search content, practice exercises, and 210 company folders.

### Resources

The resources area contains curated repository tables, newsletters, blogs, podcasts, and videos, backed by `resources/data/curated_repos.json`.

### GitHub Configuration

The repository contains issue templates, a pull-request template, funding configuration, instructions, agents, prompts, a workflow, and Markdown-oriented repository skills.

## Generated or Local-Tool Content

- `.idea/` contains IDE configuration and is excluded by repository ignore conventions.
- `.kilo/` and `.kilo/worktrees/` contain local worktree state.
- `.claude/` contains local skill linkage.
- `.agents/skills/pretty-mermaid/` contains an installed skill and dependencies, not core handbook content.
- `.docs/` contains navigation/checklist drafts with no direct links from the main README or category indexes.

## Validation Baseline

The read-only validation baseline passed:

- `python3 scripts/check_markdown_links.py`
- `python3 scripts/check_company_bank_counts.py`
- `python3 -m unittest discover -s tests`

Mermaid blocks were extracted and batch-rendered successfully during this audit session: 122 of 122.

## Orphan and Inspection Findings

- No empty project files were found in the repository content tree.
- No major navigational folder with direct subfolders and Markdown guides lacks a README index.
- `.docs/NAVIGATION_HUB.md`, `.docs/INTERLINK_CHECKLIST.md`, and `.docs/INTERLINK_IMPLEMENTATION_GUIDE.md` appear disconnected from normal navigation.
- 184 normalized company guides share a common template and should not be represented as company-verified experience.
- 729 external Markdown links require persistent live-link and source-status validation.
- Full technical accuracy for every code example and platform API could not be asserted without official-document verification and runnable platform tests.
