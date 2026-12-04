# Exercise 01: Offline-First Paginated Feed

> **Build a mobile feed that loads from a cursor-paginated API, remains useful offline, and behaves correctly when refresh and pagination overlap.**

**Suggested time:** 90–120 minutes  
**Level:** Mid-level to senior  
**Use:** Android, iOS, Flutter, or React Native implementation  
**Deliverable:** A small app/screen, tests for core behavior, and a short explanation of your design choices.

## Candidate Prompt

Implement a feed of articles sorted newest-first. The screen must:

- Show cached articles immediately when available.
- Load the first page from the network and support loading more as the user approaches the end.
- Support pull-to-refresh.
- Remain readable when offline and recover when connectivity returns or the user retries.
- Avoid duplicate items and stale responses when requests overlap.
- Show loading, empty, offline, and error states without replacing usable cached content with a blank screen.

You may use an in-memory fake API and a local persistence implementation appropriate to your platform. Do not spend time building a backend, authentication, or a full design system.

## API Contract

Assume the endpoint is:

```http
GET /articles?cursor=<opaque-cursor>&limit=20
```

The first request omits `cursor`. A successful response is:

```json
{
  "items": [
    {
      "id": "article-42",
      "title": "Designing reliable mobile sync",
      "summary": "A short preview.",
      "publishedAt": "2026-11-15T10:30:00Z"
    }
  ],
  "nextCursor": "opaque-cursor-or-null"
}
```

Contract assumptions:

- `id` is stable and unique.
- `publishedAt` is an ISO-8601 timestamp.
- The server owns feed ordering and provides an opaque continuation cursor.
- `nextCursor: null` means there are no more pages.
- Requests can fail, time out, or complete out of order.
- A refresh starts a new traversal from the first page. The client must not assume cursors are sortable or reusable across refreshes.

## Behavior and Constraints

### Data and ordering

- Use the stable article ID as the deduplication key.
- Preserve the server's newest-first order for incoming pages.
- After merging pages, keep one item per ID. If an item appears again, prefer its latest server representation without creating a duplicate.
- Persist enough state to render previously loaded items after process/app restart. Explain whether and how the pagination cursor is persisted.

### Loading and refresh

- A first-page request and a next-page request must not be duplicated by repeated triggers.
- At most one pagination request for the current feed generation should be active.
- Pull-to-refresh must start a fresh first-page load and reset pagination state when the new result is accepted.
- A response from a previous feed generation must not overwrite data or cursor state produced by a newer refresh.
- Keep cached content visible while refreshing or when a later request fails.

### Offline and errors

- Network failure while cached items exist should leave the cached feed visible and show a recoverable status.
- Network failure with no cached items should show an error state and a retry action.
- Empty results are distinct from a network error.
- Reaching the end of the feed should not trigger further page requests.

### UI and accessibility

- Provide a clear loading affordance for first load and for loading more.
- Make retry and refresh actions discoverable and accessible.
- Do not rely on color alone to communicate offline or error state.

## Acceptance Criteria

- [ ] Cached data renders before a network response is required.
- [ ] First-page success replaces or reconciles cached data according to a documented policy.
- [ ] Pagination appends new articles in server order and deduplicates by ID.
- [ ] Repeated bottom-of-list events do not issue duplicate requests.
- [ ] Pull-to-refresh resets the cursor and starts a new feed traversal.
- [ ] An older request completing after refresh cannot replace newer feed/cursor state.
- [ ] Network failure preserves cached items and gives the user a retry path.
- [ ] Empty, loading, offline, and error states are distinguishable.
- [ ] The last page does not trigger more requests.
- [ ] Core repository/state behavior is covered by deterministic tests using a fake API.

## Required Test Scenarios

At minimum, test these state transitions without relying on live network or timing sleeps:

1. **Cold start:** no cache, first page succeeds.
2. **Warm start:** cached page is rendered, then refreshed data arrives.
3. **Offline start:** cache exists, first-page request fails, cached content remains.
4. **Empty feed:** first page succeeds with no items and no cursor.
5. **Pagination:** the next page appends unique items in the expected order.
6. **Duplicate page item:** an item repeated across pages appears only once.
7. **Request coalescing:** multiple pagination triggers result in one active request.
8. **Refresh race:** an older pagination or first-page response arrives after refresh and is ignored.
9. **Pagination error:** current items remain visible and retry uses the current cursor.
10. **End of feed:** `nextCursor` is null and further pagination is a no-op.

Prefer controllable deferred/future responses in the fake API so the race test dictates completion order directly.

## Concurrency at a Glance

The critical invariant is that only responses from the current feed generation may update visible data or pagination state. This sequence shows a delayed page request racing with a refresh; the old response is rejected even if it completes successfully.

```plantuml
@startuml
!theme plain
skinparam DefaultFontColor #1f2937
skinparam ArrowColor #5b6b8c
skinparam ArrowFontColor #1f2937
skinparam ParticipantBackgroundColor #eef2fb
skinparam ParticipantBorderColor #5b6b8c
skinparam ParticipantFontColor #1f2937
skinparam SequenceLifeLineBorderColor #5b6b8c
skinparam NoteBackgroundColor #dfe5fb
skinparam NoteBorderColor #5b6b8c
skinparam NoteFontColor #1f2937
autonumber
title Feed Refresh vs. In-Flight Pagination

actor "Reader" as user
participant "Feed / Repository" as feed
participant "Articles API" as api
database "Local Store" as store

user -> feed : requestNextPage()
feed -> api : GET page(cursor=C1, generation=1)
note over feed, api : Page request remains in flight

user -> feed : refresh()
feed -> feed : generation = 2; reset cursor
feed -> api : GET first page(generation=2)

alt refreshed first page succeeds
  api --> feed : page + nextCursor=C2
  feed -> store : commit page and cursor
  store --> feed : committed
  feed --> user : show refreshed feed
else refresh fails
  api --> feed : timeout / network error
  feed --> user : keep cached items; show retry
end

api --> feed : delayed page + nextCursor=C1-next
feed -> feed : reject: response generation 1 != 2
note over feed, store : Stale response changes neither items nor cursor
@enduml
```

The exact implementation may cancel the older request, ignore its result, or do both. Cancellation alone is not a correctness guarantee: the response can race with cancellation, so state commits still need a generation/request validity check.

## Evaluation Rubric (100 points)

| Area | Points | Strong evidence |
|---|---:|---|
| State and data correctness | 25 | Stable-ID dedupe, ordering, explicit cursor state, and clear separation of cached/network data responsibilities |
| Concurrency and pagination | 25 | Duplicate triggers coalesced; refresh generation or equivalent prevents stale responses from committing |
| Offline and failure UX | 15 | Cache remains useful; empty/error/offline states differ; retry behavior is intentional |
| Persistence and lifecycle | 10 | Cached content survives restart; request and UI lifecycle ownership is explained |
| Tests | 15 | Deterministic coverage of success, failure, deduplication, and out-of-order responses |
| Communication and trade-offs | 10 | Candidate clarifies assumptions, explains choices, and identifies realistic follow-up work |

**Red flags:** replacing the screen with a spinner during every request; using list position as identity; advancing the cursor before a page is accepted; allowing stale responses to overwrite a newer refresh; or writing tests that depend on arbitrary sleeps.

## Follow-Up Questions

- What if an article changes its `publishedAt` while it appears on two pages?
- Would you persist the cursor? What happens if server-side feed contents change between app launches?
- How would you support pull-to-refresh while a page request is in flight?
- What changes if the feed is sorted by a user-selected filter?
- How would you expose this repository to a screen while preserving lifecycle cancellation?
- How would you instrument pagination failures without logging article content?
- What would change if pages were offset-based rather than cursor-based?

## Optional Extensions

Only attempt these after the required criteria are met:

- Add a filter or sort mode with independent pagination state.
- Add a stale-while-revalidate indicator and a last-updated timestamp.
- Add a saved-article action with optimistic UI and rollback on failure.
- Adapt the screen to tablet/foldable layouts while preserving scroll and request state.
- Profile a large dataset and describe how you would keep scrolling smooth.

## Self-Review

Before calling the exercise done, explain:

1. Which layer owns the source of truth and why?
2. How do you invalidate stale responses after refresh?
3. What behavior remains available offline?
4. Which tests give the strongest confidence in the implementation?
5. What would you change with another hour?

---

[⬅️ Back to Practice Hub](./README.md) · [📚 Back to the Handbook](../../README.md)
