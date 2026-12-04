# Executive Summary

**Audit date:** 2026-12-04
**Repository:** `awesome-mobile-interviews`
**Audit scope:** Repository discovery and read-only planning only.

**Post-audit implementation status:** P0/P1 automation and P2 navigation, metadata, company-directory, and confirmed folder-name work have been implemented. Structural migrations remain a separate migration review.

## Overall Health

| Category | Weight | Score | Weighted Score |
| :--- | ---: | ---: | ---: |
| Repository Architecture | 20 | 70 | 14.0 |
| Technical Content Quality | 20 | 69 | 13.8 |
| Navigation and Discoverability | 15 | 78 | 11.7 |
| Learning Experience | 15 | 80 | 12.0 |
| Maintainability | 10 | 72 | 7.2 |
| Open-Source Readiness | 10 | 78 | 7.8 |
| Scalability | 10 | 68 | 6.8 |
| **Overall** | **100** | **—** | **73 / 100** |

## Major Strengths

- Broad coverage across Android, iOS, Flutter, React Native, KMP, system design, security, testing, career, and company interview banks.
- Strong top-level separation into `career/`, `engineering/`, `platforms/`, `interviews/`, and `resources/`.
- README indexes exist for the major navigational areas.
- The repository has local-link, company-bank-count, and unit-test validation.
- The company-bank inventory is complete: 210 direct guides, with 161 product-based and 49 service-based.
- The current work added explicit NDA-safe interview contribution guidance and Copilot repository configuration.
- The Markdown validator reports 3,888 local links checked with no broken local targets.

## Major Weaknesses

- Many company-guide pages use the same normalized template, so the breadth of the directory is much larger than its verified company-specific depth.
- Several company folder names required cleanup; confirmed mismatches have since been renamed. `Cyent` remains subject to separate identity verification.
- The main README is promotional and highly dense; it is not yet a concise, persona-driven starting point.
- There is no durable guide metadata for audience, platform, difficulty, source, freshness, or verification status.
- External links have not been completely or persistently validated.
- CI validates resources and local links, but it lacks persistent Markdown linting, duplicate detection, required frontmatter or metadata checks, and a dedicated company-guide quality check.
- The `.docs/` directory appears disconnected from the main navigation and needs a repository role or removal decision.
- Some technical claims are version-sensitive and should be verified against official documentation before release.

## Top 10 Architectural Issues

1. The company-bank hierarchy has 210 flat company folders, making maintenance and discovery difficult.
2. Many company guides are generic duplicates rather than differentiated canonical content.
3. Company folder naming is inconsistent: title case, underscores, abbreviations, and possible typos coexist.
4. The `.docs/` documents are not referenced from main navigation.
5. The root README mixes marketing, navigation, inventory, and editorial status in a very long page.
6. Job-search guidance is duplicated between `interviews/02_Job_Search_Strategy.md` and `career/career-growth/04_Job_Search_and_Portfolio.md`.
7. Platform tracks have some nested implementation subfolders but varying README depth and naming conventions.
8. Banking-grade security content is highly nested and contains repeated network/security sections that may need consolidation.
9. The repository lacks canonical metadata for guide status, owner, review date, difficulty, platform, and source.
10. Generated and local tooling directories need clearer repository boundaries and ignore rules.

## Top 10 Content Quality Improvements

1. Replace generic company templates with company-specific, source-labeled evidence.
2. Add public sources and verification dates to time-sensitive API claims.
3. Mark first-hand candidate reports separately from general preparation guidance.
4. Verify Android, iOS, Flutter, React Native, and KMP examples against current official APIs.
5. Add missing practical exercises and deterministic tests to theory-heavy guides.
6. Remove unverified salary, conversion-rate, or hiring-process claims.
7. Consolidate overlapping career/job-search and interview framework content.
8. Strengthen iOS, Android, and cross-platform security/performance treatment with trade-offs.
9. Add a canonical review lifecycle: draft, reviewed, verified, and needs-refresh.
10. Improve code snippets with runnable context or explicit assumptions.

## Top 10 Navigation Improvements

1. Replace the dense root README with one concise "Choose a path" landing page.
2. Add explicit persona entry points for beginner, senior, Staff/Principal, iOS, and cross-platform learners.
3. Add a complete and filterable company-bank index instead of partial `and more` lists.
4. Clarify whether job-search guides belong in `career/` or `interviews/`.
5. Add breadcrumbs or a shared previous/next navigation pattern for numbered tracks.
6. Integrate `.docs/` or remove it from the repository content tree.
7. Add a single search/discovery page for tools, exercises, and system designs.
8. Improve anchors and stable titles for long guides.
9. Add source and freshness labels to external resource lists.
10. Add automated orphan-page detection.

## Proposed Target Structure

```text
career/
engineering/
platforms/
interviews/
  foundations/
  practice/
  company-banks/
    product/
    service/
resources/
  repositories/
  newsletters/
  videos/
audit/
.github/
scripts/
tests/
```

This is a migration recommendation, not an approved implementation.

## Migration Risks

- Moving all 210 company folders may break hundreds of relative links.
- Reorganizing numbered platform tracks may invalidate existing bookmarks.
- Renaming misspelled folders requires redirects or compatibility links.
- Combining duplicated job-search content could discard useful material.
- Updating external resources too aggressively could remove historically useful references.

## Prioritized Improvement Roadmap

1. **P0:** Establish guide metadata and company-guide verification status.
2. **P0:** Remove or clearly mark unverified company interview claims.
3. **P1:** Consolidate job-search and career navigation.
4. **P1:** Add automated Markdown lint, metadata, duplicate, and orphan checks.
5. **P1:** Add live external-link validation with controlled failure policy.
6. **P2:** Improve root README discovery and persona-based navigation.
7. **P2:** Rename only confirmed company-folder inconsistencies.
8. **P3:** Consider a documentation website or search index.

## Audit Report Locations

- [Repository Inventory](./REPOSITORY-INVENTORY.md)
- [Architecture Audit](./ARCHITECTURE-AUDIT.md)
- [Content Audit](./CONTENT-AUDIT.md)
- [Navigation Audit](./NAVIGATION-AUDIT.md)
- [Improvement Roadmap](./IMPROVEMENT-ROADMAP.md)
- [Automation Recommendations](./AUTOMATION-RECOMMENDATIONS.md)
- [File Migration Plan](./FILE-MIGRATION-PLAN.md)

## Recommended Next Action

Approve the P0 metadata and verification strategy before executing any file migrations.
