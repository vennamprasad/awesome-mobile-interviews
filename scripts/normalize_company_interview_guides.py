#!/usr/bin/env python3
"""Replace placeholder company interview pages with a consistent preparation outline."""

import argparse
import re
from pathlib import Path


PLACEHOLDER_MARKERS = (
    "Question 1",
    "Question 2",
    "Question 3",
    "[e.g.",
    "TBD",
    "TODO",
)

DISPLAY_NAMES = {
    "1mg": "1mg",
    "Albertsons": "Albertsons",
    "DAZN": "DAZN",
    "eBay": "eBay",
    "JPMorgan": "JPMorgan",
    "MongoDB": "MongoDB",
    "PhonePe": "PhonePe",
    "TCS": "TCS",
    "Tata_Neu": "Tata Neu",
    "Tech_Mahindra": "Tech Mahindra",
    "UST": "UST",
    "LTM": "LTM",
}


def display_name(folder: Path) -> str:
    return DISPLAY_NAMES.get(folder.name, folder.name.replace("_", " "))


def category_name(path: Path) -> str:
    if "service-based" in path.parts:
        return "service-based"
    return "product-based"


def guide_template(company: str, category: str) -> str:
    category_label = "Service-Based & Consulting" if category == "service-based" else "Product-Based"
    return f"""{company_frontmatter(company)}# {company} Mobile Interview Preparation

> **Status:** Community-maintained preparation outline. Interview rounds and expectations vary by role, team, location, and hiring cycle.

## Company & Role Context

- **Category:** {category_label}
- **Likely mobile focus:** Android, iOS, Flutter, React Native, or a cross-platform variant.
- **Verify before preparing:** Job description, team stack, minimum OS versions, on-call expectations, and release responsibilities.

Do not assume that every role follows the same process. Adapt this outline to the actual job description and confirm role-specific details with the recruiter.

## Typical Preparation Areas

### Coding

- Explain data structures and complexity.
- Use readable names and clear state transitions.
- Test empty, invalid, duplicate, cancelled, and offline inputs.
- Write code incrementally and communicate assumptions.
- Prefer a correct, maintainable solution over a rushed but brittle one.

### Mobile Engineering

Prepare to discuss:

- Android or iOS lifecycle behavior.
- UI state ownership and configuration changes.
- Networking, cancellation, and retry behavior.
- Local persistence and cache invalidation.
- Concurrency and thread-safety rules.
- Testing, accessibility, security, and observability.
- Memory, startup, rendering, and release quality.

### System Design

Choose a realistic mobile system and cover:

- User and device constraints.
- API and cache contracts.
- Offline behavior and synchronization.
- Pagination and stale-response handling.
- Push notifications or background processing, if relevant.
- Security and privacy.
- Observability, rollout, and rollback.

Useful repository examples:

- [Mobile system design hub](../../../engineering/system-design/README.md)
- [Real-time chat](../../../engineering/system-design/11-real-world-chat-app.md)
- [Social feed](../../../engineering/system-design/12-real-world-social-feed.md)
- [Ride sharing](../../../engineering/system-design/13-real-world-ride-sharing.md)
- [Video streaming](../../../engineering/system-design/14-real-world-video-streaming.md)

## Behavioral Preparation

Prepare specific examples for:

- A disagreement resolved through evidence.
- A technical or delivery failure and the prevention added afterward.
- A blocked dependency or ambiguous requirement.
- Mentoring, documentation, or team enablement.
- A mobile quality, security, or accessibility improvement.
- A user or business outcome you can explain clearly.

Use the [STAR framework](../../../career/leadership/04_Behavioral_Questions.md) and be ready to explain your personal contribution.

## Project Story Checklist

Prepare one project that includes:

- The user or business problem.
- The mobile stack and architecture.
- The API, persistence, and state model.
- A concurrency, offline, or lifecycle failure you handled.
- Tests and release or monitoring evidence.
- Trade-offs and what you would improve next.

## Questions to Ask

- Which Android, iOS, or cross-platform stack will I work on?
- What mobile metrics and quality gates does the team use?
- How are app-store releases, staged rollouts, and rollback handled?
- How much time is spent on feature delivery versus incidents and technical debt?
- How do mobile, backend, design, QA, and platform teams collaborate?
- What evidence demonstrates success in the first 90 days?

## Repository Practice

- [Android L1 guide](../../03_L1_Android_Developer_Guide.md)
- [iOS L1 guide](../../04_L1_iOS_Developer_Guide.md)
- [Cross-platform L1 guide](../../05_L1_Cross_Platform_Guide.md)
- [Interview master framework](../../01_Interview_Master_Framework.md)
- [Offline-first practice exercise](../../practice/01_Offline_First_Paginated_Feed.md)

---

For official and current career information, use the company's official careers page or verified job listing. Do not rely on an unverified process described by a third party.
"""


def is_placeholder(text: str) -> bool:
    return any(marker in text for marker in PLACEHOLDER_MARKERS)


FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)


def has_frontmatter(text: str) -> bool:
    return bool(FRONTMATTER_RE.match(text))


def company_frontmatter(company: str) -> str:
    return (
        "---\n"
        f'title: "{company} Mobile Interview Preparation"\n'
        "audience: all\n"
        "platform: cross-platform\n"
        "difficulty: intermediate\n"
        "status: community-maintained\n"
        "source: community-preparation\n"
        "owner: unassigned\n"
        "last_reviewed: 2026-12-04\n"
        "---\n\n"
    )


def normalize(root: Path, write: bool) -> tuple[int, list[Path]]:
    changed = []
    for category in ("product-based", "service-based"):
        category_dir = root / "interviews" / "company-banks" / category
        if not category_dir.is_dir():
            continue
        for folder in sorted(category_dir.iterdir()):
            if not folder.is_dir():
                continue
            for guide in sorted(folder.glob("*.md")):
                text = guide.read_text(encoding="utf-8")
                if is_placeholder(text):
                    updated = guide_template(display_name(folder), category)
                elif not has_frontmatter(text):
                    updated = company_frontmatter(display_name(folder)) + text
                else:
                    if re.search(r"\nowner:\s*", text):
                        continue
                    updated = re.sub(
                        r"(status:\s*[^\n]+\nsource:\s*[^\n]+\n)",
                        r"\1owner: unassigned\n",
                        text,
                        count=1,
                    )
                    if updated == text:
                        continue
                if write:
                    guide.write_text(updated, encoding="utf-8")
                changed.append(guide)
    return len(changed), changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--write", action="store_true", help="Rewrite placeholder guides")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    count, changed = normalize(root, args.write)
    action = "Updated" if args.write else "Would update"
    print(f"{action} {count} placeholder company interview guides.")
    if not args.write:
        for path in changed:
            print(f"- {path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
