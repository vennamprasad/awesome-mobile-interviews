# 🏗️ Design a Mobile AI Assistant

> **A system-design interview walkthrough for a mobile assistant that answers questions about a user's authorized content, streams responses, and can invoke a small set of app tools.**

This case study brings together the AI foundations, cloud integration, structured output, RAG, privacy, and evaluation practices in this hub. It is a design exercise, not a prescription to make every app agentic.

## 1. Clarify the Problem

Assume the product is an authenticated mobile assistant that can:

- Answer questions using content the signed-in user is allowed to access.
- Stream a response with citations to that content.
- Optionally propose a small number of app actions, such as creating a reminder.
- Work gracefully when the network or model provider is unavailable.

Before drawing boxes, clarify:

- Which data sources are in scope, and how do their permissions work?
- Is the assistant read-only, or may it create or modify records?
- Which platforms, locales, accessibility needs, and connectivity conditions matter?
- What latency, quality, availability, retention, and cost targets does the product require?
- Does any data have special handling requirements?

Do not invent numeric service-level objectives without product context. Establish them with stakeholders and measure them against representative devices, networks, users, and workloads.

## 2. Functional and Non-Functional Requirements

### Functional

1. Authenticate a user and scope every request to that user's permissions.
2. Accept a text query and optional, explicitly selected context.
3. Retrieve relevant content and return a grounded answer with valid sources, or abstain when evidence is insufficient.
4. Stream progress and response text for interactive requests.
5. Support cancellation, retry, and conversation history according to the product's retention policy.
6. If tools are enabled, present a proposed action and execute only after trusted validation and required user confirmation.

### Non-functional

- **Security and privacy:** protect credentials, enforce authorization, minimize retained data, and prevent cross-account retrieval.
- **Reliability:** handle intermittent mobile connectivity, provider failure, invalid model output, and duplicate requests.
- **Performance:** measure time to first useful output and time to completion, not just model inference duration.
- **Cost control:** bound input, output, concurrency, retries, and per-account usage on the backend.
- **Quality:** measure retrieval and answer correctness independently and support safe abstention.
- **Accessibility:** expose streaming updates without overwhelming assistive technology; preserve keyboard, screen-reader, and dynamic text usability.
- **Operability:** support staged rollouts, model/prompt versioning, privacy-preserving telemetry, and rollback.

## 3. High-Level Architecture

```mermaid
flowchart LR
    subgraph Device["Mobile App"]
        UI["Assistant UI"]
        State["Conversation State"]
        Client["AI API Client"]
        ToolUI["Action Review UI"]
        UI --> State --> Client
        Client --> UI
        UI --> ToolUI
    end

    subgraph Trusted["Trusted Backend"]
        Gateway["API Gateway"]
        Auth["Authentication & Authorization"]
        Orchestrator["Request Orchestrator"]
        Retrieval["Permission-Aware Retrieval"]
        Policy["Output Validation & Tool Policy"]
        Jobs["Conversation / Job Store"]
        Gateway --> Auth --> Orchestrator
        Orchestrator --> Retrieval
        Orchestrator --> Policy
        Orchestrator --> Jobs
    end

    Sources["Authorized Content Sources"] --> Retrieval
    Index["Search / Vector Index"] --> Retrieval
    Orchestrator --> Provider["Model Provider"]
    Policy --> Tools["Allowlisted App Services"]
    Client <-->|"HTTPS / event stream"| Gateway
```

### Component responsibilities

- **Mobile app:** renders explicit request states, preserves user drafts, starts and cancels requests, validates response envelopes, and obtains confirmation for actions.
- **API gateway:** applies transport-level protections, request size limits, and routing.
- **Authentication and authorization:** derives identity from a trusted credential and resolves allowed resources for each request.
- **Orchestrator:** selects a server-managed task configuration, coordinates retrieval and generation, enforces budgets, and normalizes provider-specific events.
- **Retrieval service:** returns only authorized, current candidate evidence and stable source identifiers.
- **Output and tool policy:** parses structured results, validates citations and tool arguments, applies business rules, and requires confirmation where appropriate.
- **Model provider:** performs the configured inference; it is an external dependency, not an authority boundary.
- **Stores and indexes:** persist only required conversation/job state and derived content under explicit retention and deletion policies.

## 4. Request and Streaming Flow

1. The user submits a query. The app creates a request ID and displays a cancellable pending state.
2. The app sends the query and authentication credential to the app backend over HTTPS. A provider API key is not included in the app.
3. The backend authenticates the user, checks quotas, validates input size, and derives the authorized content scope.
4. The retrieval layer searches within that scope, applies filters, ranks candidates, and returns bounded evidence with source IDs.
5. If evidence is insufficient, the backend can return an explicit abstention or ask for clarification without generating an unsupported answer.
6. Otherwise, the orchestrator sends a bounded prompt and evidence to the selected model.
7. The backend emits normalized stream events. The app renders text deltas but does not treat partial structured data as a completed result.
8. On completion, the backend validates the response contract and citations. The app renders source links from trusted metadata.
9. If the result proposes an action, the app presents the exact action and parameters. The backend reauthorizes when the confirmed action is submitted.
10. Cancellation propagates upstream where supported. The app ignores late events for a cancelled or superseded request.

For streams that must continue after the app backgrounds, use a durable job resource and status endpoint rather than relying on an open foreground connection.

## 5. API and Data Model Sketch

Illustrative request:

```json
{
  "request_id": "client-generated-unique-id",
  "conversation_id": "conversation-id",
  "message": "Summarize my latest project update",
  "locale": "en"
}
```

Illustrative event envelope:

```json
{
  "request_id": "client-generated-unique-id",
  "event": "answer.delta",
  "sequence": 3,
  "data": {
    "text": "The project is on track..."
  }
}
```

Potential backend records include:

- **Conversation:** opaque ID, owner/tenant, creation time, retention state.
- **Message:** conversation ID, role, content reference or redacted content, model/config version, timestamps.
- **Request/job:** request ID, idempotency scope, status, budget, cancellation state, and expiry.
- **Retrieved evidence:** stable source and chunk IDs, source version, access scope, and index version.
- **Tool proposal:** allowlisted tool name, validated typed arguments, expiry, authorization context, and confirmation state.

The actual schema should minimize stored data. A request ID is a correlation key, not proof of identity or authorization. Provider-specific usage fields should be normalized and kept separate from user-visible content.

## 6. State, Consistency, and Cancellation

On the device, model the UI state explicitly:

```text
Idle -> Submitting -> Streaming -> Completed
                         |             |
                         -> Cancelled  -> ActionPendingConfirmation
                         -> Failed          -> Executing -> Completed / Failed
```

Use the backend as the source of truth for durable conversations, request status, permissions, and tool execution. The device may keep a local presentation cache or draft, but it should not assume a streamed partial answer is committed or complete.

Cancellation is best-effort. The client should close the stream, stop rendering, and mark the request cancelled locally. The gateway and orchestrator should propagate cancellation upstream where supported. The backend should prevent a cancelled or expired tool proposal from being executed later.

For retries:

- Retry only transient failures, with bounded backoff and jitter where appropriate.
- Do not silently replay a partially displayed generation; a new generation may differ and incur additional cost.
- Use server-enforced idempotency for durable job creation and action submission.
- Return stable request status when a client reconnects to a job.

## 7. Retrieval, Permissions, and Data Lifecycle

Index source data asynchronously using versioned documents and chunks. Store enough metadata to enforce authorization, track freshness, render citations, and remove derived content when a source is deleted or permissions change.

At query time:

- Authenticate the requester and compute the allowed scope before retrieval.
- Enforce tenant and user filters in the trusted search/data layer.
- Recheck access for cached results and citations.
- Bound candidate count and context size; remove duplicates and irrelevant material.
- Resolve citations only against the retrieved set and current authorized source metadata.
- Return an explicit insufficient-evidence result when candidates do not meet the product's threshold.

Conversation content, prompts, retrieved documents, embeddings, tool arguments, and telemetry each need documented retention, access, deletion, and provider-handling rules. Avoid retaining raw prompts and completions unless there is a clear, reviewed product need.

## 8. Failure Modes and Degradation

| Failure | User-visible behavior | System response |
|---|---|---|
| Offline or request timeout | Preserve draft; show retry or non-AI option | Stop or expire request; do not imply completion |
| Provider unavailable or rate-limited | Explain temporary unavailability | Circuit-break or shed load; return structured error |
| Retrieval has no suitable evidence | Say evidence was insufficient or ask a question | Do not generate a confident unsupported answer |
| Invalid, refused, or truncated output | Show a recoverable failure or refusal state | Reject result; record a privacy-safe error category |
| Access revoked during request | Do not show now-unauthorized evidence | Reauthorize before response delivery or action execution |
| User cancels or navigates away | Stop updates and preserve user-authored text | Propagate cancellation; ignore late events |
| Tool call is malformed or unauthorized | Ask the user to revise or explain unavailable action | Reject in trusted code; never widen permissions |
| Index update is delayed | Show source freshness where relevant | Monitor indexing lag; retain version/rollback controls |

Do not silently fall back from cloud to local inference if the data-sharing or quality behavior changes. Make the active mode clear where users need to know.

## 9. Scale and Cost Controls

Avoid premature capacity assumptions. Estimate load using expected active users, requests per user, average input/output size, concurrency, and peak-to-average ratio. Measure actual provider latency and usage before setting budgets.

Common controls:

- Per-user and per-tenant rate and spend limits.
- Maximum input size, retrieved context size, output budget, and tool-loop count.
- Concurrency limits and queueing for durable work.
- Provider timeouts, circuit breakers, and bounded retries.
- Caching only for results that are safe to share and remain permission-correct; scope cache keys by identity, data version, locale, and configuration as needed.
- Model routing by task and measured quality, with explicit policy and privacy compatibility.
- Indexing pipelines that batch work and expose lag and failure metrics.

The user's device should not carry global secrets or be trusted to enforce quotas. The backend remains responsible for authorization and cost controls.

## 10. Evaluation and Observability

Evaluate the pipeline in stages:

- **Retrieval:** Recall@k, MRR/nDCG, freshness, and unauthorized-result count.
- **Answer:** correctness, grounding, citation validity, abstention quality, and task success.
- **Tool path:** valid tool selection, argument validation, authorization rejection, confirmation compliance, and duplicate execution.
- **Mobile experience:** time to first useful output, completion latency, cancellation, retry, abandonment, and user correction.
- **Operations:** provider errors, timeout rate, cost per completed task, index lag, and fallback frequency.

Use a reviewed, versioned dataset spanning common, ambiguous, missing-evidence, adversarial, multilingual, and permission-scoped cases. Compare prompt, model, and index changes before rollout; monitor important slices and retain a rollback path.

Do not log raw user content by default. Correlate requests with short-lived identifiers and privacy-safe categories, and set access and retention controls for any diagnostic data.

## 11. Interview Walkthrough and Trade-Offs

In an interview, state assumptions before selecting infrastructure. Start from the user journey, identify trust boundaries, then trace one request end-to-end.

Discuss these trade-offs explicitly:

- **Cloud vs local:** model capacity and central policy versus offline support, local resource use, and data locality.
- **Streaming vs complete response:** perceived latency versus protocol complexity, partial-output safety, and cancellation.
- **RAG vs model knowledge:** current authorized evidence versus indexing and retrieval complexity.
- **Synchronous request vs durable job:** interactive UX versus work that must outlive a screen or process.
- **Tool autonomy vs confirmation:** convenience versus impact, authorization, and user control.
- **More context vs bounded context:** potential coverage versus cost, latency, and distraction.

Avoid claiming RAG eliminates hallucinations, schema output guarantees correctness, on-device execution guarantees privacy, or cancellation always stops provider work.

## Interview Follow-Ups

**How do you prevent a cross-tenant data leak in RAG?**  
Derive scope from authenticated server-side identity and enforce filters in retrieval. Recheck cache keys and citation resolution, then test cross-tenant cases as a release-blocking invariant.

**How do you handle the user cancelling after seeing part of an answer?**  
Stop rendering and propagate cancellation, mark the response incomplete, and offer an explicit retry. Do not silently restart and present a different generated answer as a continuation.

**How do you add an action such as creating a reminder?**  
Let the model propose a typed, allowlisted action. Validate arguments and permissions in trusted code, display the exact action for user confirmation, and reauthorize at execution time using server-enforced idempotency where appropriate.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
