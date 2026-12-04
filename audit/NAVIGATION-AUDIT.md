# Navigation Audit

## Main README

`README.md` provides many entry points and an experience-level section. Its strengths are broad coverage and clear goals. Weaknesses include excessive density, repeated promotional claims, and limited distinction between learning, interview, and career navigation.

## README and Index Assessment

Major README indexes exist in:

- `career/README.md`
- `career/career-growth/README.md`
- `career/leadership/README.md`
- `engineering/README.md`
- `interviews/README.md`
- `interviews/practice/README.md`
- `interviews/product-based/README.md`
- `interviews/service-based/README.md`
- `platforms/README.md`
- `platforms/android/README.md`
- `platforms/ios/README.md`
- `platforms/cross-platform/README.md`
- `resources/README.md`

No major navigational folder with direct subdirectories and Markdown guides was found missing a README index.

## Broken Internal Links

Read-only validation passed:

- 3,888 local Markdown links checked
- No broken local target
- No repository-exit or exact-casing link issue reported

## External Link Concerns

- 729 external Markdown links were found.
- There is no complete persistent external-link report or source-freshness state.
- `resources/` has a live-resource validator, but the rest of the repository may contain stale official and third-party URLs.
- External links in company-bank pages may become outdated when careers pages change.

## Orphan Documentation

The following `.docs/` files are not referenced from the main Markdown navigation:

- `.docs/NAVIGATION_HUB.md`
- `.docs/INTERLINK_CHECKLIST.md`
- `.docs/INTERLINK_IMPLEMENTATION_GUIDE.md`

They should either be integrated into repository-maintainer documentation or relocated/removed.

## Company Navigation

The product and service indexes do not display every direct company guide as an individual row. A partial highlighted list and `and more` text require users to browse the folder or rely on GitHub search.

## Specific Navigation Improvements

1. Add a concise landing-page "Start Here" section.
2. Add one persona selector: beginner, experienced, senior, Staff/Principal, iOS, and cross-platform.
3. Add a complete company-bank table or generated directory.
4. Clarify job-search ownership between interview and career sections.
5. Add previous/next links to numbered guides.
6. Add breadcrumbs to nested subject tracks.
7. Link cross-platform comparison pages from both Android and iOS tracks.
8. Add `Last reviewed` and source labels for external resources.
9. Add a single practice and exercises index.
10. Add a maintainers-only navigation link for `.docs/` and audit reports.

## Path and Naming Risks

- Existing company-folder names may conflict with canonical display names.
- Confirmed company-name corrections have been applied, including Albertsons, DAZN, JPMorgan, MongoDB, PhonePe, Tata Neu, LTM, TCS, Tech Mahindra, and UST.
- `interviews/service-based/Cyent/` and `Cyient/` require separate identity verification before any merge or removal.
