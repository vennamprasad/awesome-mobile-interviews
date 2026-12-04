# Architecture Audit

## Current Architecture

The repository is organized as a handbook with five primary domains:

- `career/`
- `engineering/`
- `platforms/`
- `interviews/`
- `resources/`

Numbered guides and README indexes provide a reasonably consistent learning-hub pattern. The company-bank model is a two-category directory hierarchy beneath `interviews/product-based/` and `interviews/service-based/`.

## Architectural Strengths

- Separation of role and platform knowledge is understandable.
- README indexes provide local navigation for major domains.
- Numbered learning tracks improve sequence and browser discovery.
- Company guides use a direct company-folder convention.
- Shared scripts and tests make counts and local links maintainable.
- Copilot instructions and audit agents now provide repository-specific guidance.

## Architectural Weaknesses

### 1. Company-bank scale

The 210 company folders are large and mostly one-file, while the normal template is repeated. This is manageable for links but weak for editorial ownership and meaningful company-specific depth.

### 2. Naming inconsistency

Confirmed company-name cleanup is now applied for names such as:

- `Albertsons`
- `DAZN`
- `JPMorgan`
- `MongoDB`
- `PhonePe`
- `Tata_Neu`
- `LTM`
- `TCS`
- `Tech_Mahindra`
- `UST`

`Cyent` alongside `Cyient` remains subject to separate identity verification.

Renaming should be deferred until repository history and incoming external links are checked.

### 3. `.docs/` has an unclear role

The `.docs/` directory contains planning-oriented navigation documents but is not linked from the main README or category indexes. It may be an abandoned planning area or an intended contribution resource.

### 4. Overlapping job-search content

Job search appears in both `interviews/02_Job_Search_Strategy.md` and `career/career-growth/04_Job_Search_and_Portfolio.md`. One should be the canonical tactical guide and the other a career-oriented cross-reference.

### 5. Platform taxonomy inconsistency

Cross-platform content is in `platforms/cross-platform/`, while Flutter, KMP, and React Native are distributed as subfolders. Android and iOS have numbered curriculum structures, but cross-platform lacks a similarly strong root index.

### 6. Security guide nesting

`engineering/security/Banking_Grade_Security_Guide/` has 23 numbered files plus a separate security README. It overlaps the root security overview and should be audited as a canonical or nested track.

### 7. Missing content metadata

Files lack a uniform description of:

- Audience level
- Platform
- Review status
- Last reviewed date
- Source type
- Canonical owner

### 8. Dense root README

`README.md` combines marketing, navigation, learning paths, pillar summaries, and resource links. It remains useful but can become slower to maintain as content grows.

## Proposed Directory Structure

The following is a planning-only target:

```text
career/
  career-growth/
  leadership/
engineering/
  ai/
  architecture/
  backend/
  security/
  testing/
  tools/
platforms/
  android/
  ios/
  cross-platform/
    flutter/
    react-native/
    kotlin-multiplatform/
interviews/
  frameworks/
  practice/
  l1/
  company-banks/
    product-based/
    service-based/
resources/
  repositories/
  newsletters/
  videos/
audit/
.github/
scripts/
tests/
```

This proposal should not replace the current structure without a link-impact and migration review.

## Migration Principles

1. Preserve numbered learning tracks unless a canonical-guide problem requires moving them.
2. Keep existing company-folder paths until redirects or compatibility links exist.
3. Separate index/navigation changes from content moves.
4. Move only files with clear ownership and measurable discovery benefit.
5. Use automated link rewriting and build validation during implementation.

## Priority Findings

| Finding | Priority | Risk |
| :--- | :--- | :--- |
| Company-guide metadata and verification | P0 | Low |
| Canonical job-search location | P1 | Medium |
| Company-folder name cleanup | P2 | High |
| Cross-platform learning index | P1 | Medium |
| `.docs/` integration or removal | P2 | Low |
| Banking-security overlap review | P2 | Medium |
| Root README simplification | P1 | Medium |
