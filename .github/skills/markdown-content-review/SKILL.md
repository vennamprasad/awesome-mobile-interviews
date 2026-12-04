---
name: markdown-content-review
description: Review, organize, and improve Markdown content for the Awesome Mobile Interviews handbook without limiting the work to broken-link checks.
---

# Markdown Content Review

Use this skill when reviewing or updating documentation in this repository, especially handbook guides, README indexes, career content, interview banks, or technical learning tracks.

## Workflow

1. Inspect the target folder or file and its nearest README index.
2. Review content for the repository's audience: mobile engineers at entry, mid, senior, staff, leadership, and cross-platform levels.
3. Check whether every guide is:
   - Technically accurate and sufficiently current.
   - Clearly written for its stated experience level.
   - Substantive rather than promotional or repetitive.
   - Mobile-specific where the topic is mobile-related.
   - Distinct from adjacent guides.
   - Supported by actionable examples, code, trade-offs, pitfalls, or exercises.
4. Review structure after content:
   - Logical folder grouping.
   - Consistent numbered file names.
   - A README index in each navigational folder.
   - Relative links and discoverability from the relevant hub.
5. Make only precise, directly related edits. Preserve unrelated contributor work.
6. Run repository validation after editing:

```bash
python3 scripts/check_markdown_links.py
python3 scripts/check_company_bank_counts.py
python3 -m unittest discover -s tests
```

## Content Standard

Use descriptive titles, short sections, scannable tables, and clear examples. Prefer evidence and caveats over absolute claims.

For a question-and-answer guide:

```markdown
### Q: The question

**Difficulty:** Entry-Level | Mid-Level | Senior/Staff
**Category:** Android, iOS, Flutter, React Native, or another relevant area

#### Short Answer
A direct 10-second explanation.

#### Detailed Explanation
Mechanics, architecture, platform behavior, and trade-offs.

#### Production Example
A concise modern code sample that is actually representative of the claim.

#### Pitfalls and Follow-Ups
Common misconceptions and likely interviewer follow-up questions.
```

For career and leadership guides, prefer real, mobile-aware scenarios and avoid fabricated metrics or universal rules. Include appropriate caveats for location, company policy, employment law, accessibility, inclusion, and compensation.

## Folder-by-Folder Review

When asked to review the repository folder by folder:

1. Start with the folder's README.
2. List the direct guides and subfolders.
3. Review content quality, missing topics, duplication, and naming.
4. Report concrete findings and make agreed improvements.
5. Move to the next folder only after validation of the current folder.

Do not make link validation the primary finding. Broken links are a mechanical check, while content review should address accuracy, usefulness, completeness, and organization.

## Mermaid

Use Mermaid for diagrams when it improves understanding. Keep diagrams limited to the information they explain and preserve existing repository styling.

## New or Renamed Files

- Use the repository's existing numbering convention for ordered tracks.
- Use descriptive snake_case or existing title-case conventions consistently with nearby files.
- Update every direct index and the root README when a new guide changes discoverability.
- Use relative links and verify exact path casing.

