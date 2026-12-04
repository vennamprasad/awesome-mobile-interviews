# File Migration Plan

**Status:** Planning only. No file moves are recommended for execution until approved.

**Post-audit implementation:** Confirmed company-name folder corrections and guide-file renames have been applied. Large category restructuring, such as moving all company banks beneath a new `company-banks/` directory, remains deferred.

## Migration Mapping

| Existing Path | Proposed Path | Reason | Priority | Risk |
| :--- | :--- | :--- | :--- | :--- |
| `interviews/product-based/` | `interviews/company-banks/product-based/` | Group company banks consistently under interview foundations | P2 | High |
| `interviews/service-based/` | `interviews/company-banks/service-based/` | Group company banks consistently under interview foundations | P2 | High |
| `interviews/02_Job_Search_Strategy.md` | Keep current or move to `career/career-growth/04_Job_Search_and_Portfolio.md` | Resolve duplicate canonical ownership | P1 | Medium |
| `interviews/01_Interview_Master_Framework.md` | `interviews/frameworks/Interview_Master_Framework.md` | Separate framework from platform guides | P3 | Medium |
| `interviews/practice/` | `interviews/practice/` | Already a clear canonical location | P3 | Low |
| `platforms/cross-platform/` | Keep structure; add full README learning sequence | Improve discoverability without file moves | P1 | Low |
| `engineering/security/Banking_Grade_Security_Guide/` | Keep nested initially; add canonical link from security README | Audit overlap before moving | P2 | Medium |
| `.docs/` | Integrate under `.github/` or remove after maintainer decision | Clarify repository-maintainer-only documentation | P2 | Low |
| `interviews/product-based/Albertsons/` | Keep current canonical folder | Confirmed official name | P3 | Low |
| `interviews/service-based/Cyent/` | Keep separate until identity verification | Possible duplicate organization | P2 | Medium |
| `interviews/product-based/PhonePe/` | Keep current canonical folder | Confirmed brand name | P3 | Low |
| `interviews/service-based/TCS/` | Keep current canonical folder | Confirmed brand name | P3 | Low |
| `interviews/service-based/LTM/` | Keep current canonical folder | Official 2026 legal name | P3 | Low |

## Internal Links That Could Break

- Root README links to `interviews/02_Job_Search_Strategy.md`.
- The interview README links to both company-bank categories.
- Career and interview guides cross-link the master framework.
- Company guides link to platform and engineering guides.
- Company README tables link directly into 210 folders.
- `.docs/` references are mostly unintegrated but may be used outside Git.

## External References That Could Break

- GitHub search links and issue links may encode old paths.
- External articles or repositories may link to old company folders.
- SEO and README badges may rely on stable `README.md` locations.
- Community forks may preserve existing paths independently.

## README Updates Required

Before any approved migration:

1. Update root `README.md`.
2. Update `interviews/README.md`.
3. Update product and service company indexes.
4. Update `ROADMAP.md`.
5. Update career and interview cross-links.
6. Update Copilot instructions and prompts with approved paths.
7. Add redirects or compatibility index pages for renamed companies.

## Compatibility Considerations

- Keep old folders in place for at least one announced migration period.
- Add deprecation README files in old locations.
- Avoid removing high-ranked external bookmark paths immediately.
- Preserve git history and use `git mv` only after approval.

## Files That Should Not Be Moved

- `README.md`
- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `SECURITY.md`
- `LICENSE`
- `ROADMAP.md`
- Existing numbered platform tracks
- Resource JSON or synchronization scripts
- Existing company folder paths until aliases or redirects are approved
