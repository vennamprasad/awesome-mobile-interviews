# Automation Recommendations

## Existing Functionality

The repository currently has:

- Resource catalog validation and Markdown table synchronization.
- Local Markdown link validation.
- Company-bank count validation.
- Python unit tests.
- Pull-request and issue templates.
- Scheduled resource validation.
- Repository-specific Copilot instructions, agents, prompts, and Markdown instructions.

## Recommended GitHub Actions

### P0: Metadata validation

Add a workflow that validates guide metadata for:

- Required title
- Audience or platform
- Status
- Source type
- Last-reviewed date
- No secrets or private assessment content

### P0: Company-bank quality

Add a workflow that:

- Counts direct company folders.
- Requires a README entry for new companies.
- Distinguishes generic from first-hand content.
- Prevents placeholder markers in submitted company guides.
- Refreshes or validates count markers.

### P1: Markdown lint

Add markdownlint or a repository-specific equivalent for:

- Heading consistency
- List formatting
- Table formatting
- Trailing whitespace
- Duplicate headings
- Local link syntax

### P1: External link validation

Add scheduled and pull-request link checking with:

- Retry and timeout handling
- Allowlist for unstable hosts
- A stale-link report rather than immediate failure for every transient 429
- Separate handling for careers, documentation, and resource links

### P1: Duplicate content detection

Compare normalized headings and paragraphs across guides. Report:

- Near-duplicate company pages
- Repeated interview questions
- Overlapping canonical explanations
- Repeated code blocks

### P1: Mermaid validation

Extract fenced Mermaid blocks and render or parse them. Fail only for definite syntax errors, not unsupported local rendering differences.

### P2: Missing README detection

For every navigational folder containing direct guides or subfolders, require a README or document an intentional exception.

### P2: File naming validation

Check:

- Guide numbering
- Stable hyphen/underscore convention
- Case collisions
- Known company-name aliases
- README naming

### P2: Pull-request documentation checks

Require changed guides to identify:

- Verification source
- Audience
- Affected platform
- Last-reviewed date
- Test or validation commands

## CI Consolidation

Consider a single `validate_content.yml` workflow for:

- Markdown lint
- Local and external links
- Company counts
- Duplicate checks
- Metadata
- Unit tests
- Mermaid parsing

Keep `validate_resources.yml` focused on live resource catalog validation.

## Open-Source Quality Gates

Add:

- `CODEOWNERS`
- Branch protection
- Required status checks
- Dependabot or equivalent dependency updates
- Security policy review
- Contributor template for verified interview experiences

## Validation Commands to Preserve

```bash
python3 scripts/check_markdown_links.py
python3 scripts/check_company_bank_counts.py
python3 -m unittest discover -s tests
python3 scripts/sync_resources.py validate
```
