# Improvement Roadmap

## P0: Critical

### 1. Introduce guide verification metadata

- **Description:** Add audience, platform, status, source, last-reviewed, and owner fields.
- **Expected benefit:** Prevents generic company or API claims from being perceived as verified.
- **Complexity:** Medium
- **Dependencies:** Metadata convention and migration script

### 2. Prevent unverified company claims

- **Description:** Mark company guides as `community-general`, `public-report`, or `first-hand`.
- **Expected benefit:** Improves trust and NDA/compliance safety.
- **Complexity:** Low
- **Dependencies:** Existing interview issue and PR templates

### 3. Add canonical guide ownership

- **Description:** Assign maintainers or subject owners to major tracks.
- **Expected benefit:** Makes review cycles maintainable.
- **Complexity:** Medium
- **Dependencies:** Governance policy

## P1: High Priority

### 4. Add Markdown linting

- **Description:** Add heading, link, whitespace, and table checks.
- **Expected benefit:** Reduces formatting regressions.
- **Complexity:** Low
- **Dependencies:** A stable lint profile

### 5. Add metadata validation

- **Description:** Validate required frontmatter or comments on selected guide types.
- **Expected benefit:** Makes status and audience discoverable.
- **Complexity:** Medium
- **Dependencies:** P0 metadata convention

### 6. Add duplicate-content detection

- **Description:** Detect repeated headings, paragraphs, and company templates.
- **Expected benefit:** Preserves canonical explanations.
- **Complexity:** Medium
- **Dependencies:** Text-normalization and threshold policy

### 7. Consolidate job-search navigation

- **Description:** Make `interviews/02_Job_Search_Strategy.md` the tactical canonical guide and cross-link career portfolio guidance.
- **Expected benefit:** Removes user confusion and duplicate maintenance.
- **Complexity:** Low
- **Dependencies:** Approved content ownership

### 8. Improve cross-platform navigation

- **Description:** Add a complete cross-platform learning index with Flutter, React Native, and KMP completion criteria.
- **Expected benefit:** Improves beginner and mid-level discoverability.
- **Complexity:** Medium
- **Dependencies:** Cross-platform content audit

### 9. Add external-link reporting

- **Description:** Schedule a live-link check and generate an actionable stale-link report.
- **Expected benefit:** Reduces 404s and outdated resource trust risk.
- **Complexity:** Medium
- **Dependencies:** Link checker and rate-limit handling

## P2: Medium Priority

### 10. Simplify root README

- **Description:** Move exhaustive inventory summaries to index pages.
- **Expected benefit:** Faster onboarding and less merge churn.
- **Complexity:** Medium
- **Dependencies:** Navigation redesign

### 11. Generate a complete company-bank directory

- **Description:** Generate or maintain a linked table for all 210 guides.
- **Expected benefit:** Removes partial list and `and more` ambiguity.
- **Complexity:** Medium
- **Dependencies:** Company inventory script

### 12. Rename confirmed company folders

- **Description:** Correct verified misspellings and aliases with redirect support.
- **Expected benefit:** Better search and canonical naming.
- **Complexity:** High
- **Dependencies:** Migration plan and link rewriting

### 13. Integrate or remove `.docs/`

- **Description:** Assign a maintainer role or remove planning-only files.
- **Expected benefit:** Reduces orphan documentation.
- **Complexity:** Low
- **Dependencies:** Maintainer decision

### 14. Add previous/next navigation

- **Description:** Add sequence navigation to numbered tracks.
- **Expected benefit:** Easier curriculum completion.
- **Complexity:** Medium
- **Dependencies:** Stable guide URLs

## P3: Future Enhancement

### 15. Documentation website

- **Description:** Consider a searchable static site over the Markdown repository.
- **Expected benefit:** Stronger discovery, filtering, versions, and feedback.
- **Complexity:** High
- **Dependencies:** Build and publishing infrastructure

### 16. Content freshness dashboard

- **Description:** Visualize guides by review date and status.
- **Expected benefit:** Prioritized maintenance.
- **Complexity:** Medium
- **Dependencies:** Metadata adoption

### 17. Automated technical examples

- **Description:** Run validated snippets or test-backed interview answers.
- **Expected benefit:** Higher trust in code content.
- **Complexity:** High
- **Dependencies:** Language-specific test harnesses
