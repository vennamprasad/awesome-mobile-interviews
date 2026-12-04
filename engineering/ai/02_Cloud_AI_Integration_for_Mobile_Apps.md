# ☁️ Integrating Cloud AI into a Mobile App

> **Design a reliable mobile-to-backend-to-model path without shipping provider secrets, blocking the UI, or treating generated output as trusted application state.**

## 1. Recommended Request Path

For most production mobile apps, use a backend you control between the app and the model provider:

```mermaid
sequenceDiagram
    participant UI as Mobile UI
    participant App as App Data Layer
    participant API as App Backend
    participant LLM as Model Provider

    UI->>App: Submit user-approved request
    App->>App: Validate size and local state
    App->>API: HTTPS request + user access token
    API->>API: Authenticate, authorize, apply limits
    API->>LLM: Provider request using server-held credential
    LLM-->>API: Result or stream
    API-->>App: Normalized response or events
    App-->>UI: Render progress, result, or recoverable error
```

The backend is not mandatory for every prototype, but it is usually the right boundary when the app needs account-aware data, shared policy, provider credentials, centralized quotas, or auditable operations.

Never embed a long-lived provider API key in an Android or iOS binary. App binaries and runtime traffic can be inspected. Authenticate the user to your backend using the app's established session mechanism; the backend should enforce authorization and call the model provider using server-side credentials.

## 2. Define an App-Owned API Contract

Avoid coupling the mobile UI directly to a provider's request and response schema. A small app-owned contract lets the backend change providers, models, or policy without forcing the client to understand each vendor's format.

Illustrative request:

```json
{
  "request_id": "client-generated-unique-id",
  "task": "summarize",
  "input": "Text the user chose to summarize",
  "locale": "en"
}
```

Illustrative response:

```json
{
  "request_id": "client-generated-unique-id",
  "status": "completed",
  "output": {
    "text": "A concise summary."
  },
  "usage": {
    "input_units": 120,
    "output_units": 35
  }
}
```

The exact fields depend on the product. Keep client inputs narrow: expose supported tasks and validated parameters rather than accepting arbitrary provider settings or unrestricted tool definitions from the app. Treat model output as untrusted; parse, validate, and apply product policy before using it.

## 3. Streaming for Interactive Responses

Streaming can improve perceived responsiveness for text-generation tasks, but it adds protocol and lifecycle complexity. One common design uses Server-Sent Events (SSE) over an HTTPS response. The backend translates provider-specific events into a stable app-owned event stream.

An illustrative event sequence:

```text
event: response.started
data: {"request_id":"..."}

event: response.delta
data: {"text":"A concise"}

event: response.delta
data: {"text":" summary."}

event: response.completed
data: {"finish_reason":"stop"}
```

Define behavior for malformed events, unknown event types, connection loss, and stream completion. A client should append only validated text deltas, stop rendering when cancelled, and distinguish a completed response from a truncated stream. If the feature requires a complete structured object, do not treat partial JSON as valid output; buffer and validate the completed payload or use an explicitly designed incremental schema.

SSE is server-to-client streaming; cancellation is typically expressed by closing the client request. Ensure the backend observes that disconnect and cancels upstream work when supported. Cancellation is best-effort: a provider may already have processed some or all of the request.

For long-running work that must continue after the app backgrounds or disconnects, prefer a job resource: submit the job, return an identifier, and let the client observe status through polling or a notification. Do not rely on a foreground streaming connection as a durable job queue.

## 4. Mobile Lifecycle, Cancellation, and State

Tie each request to the user's explicit action and the owning screen or workflow:

- Disable accidental duplicate submissions while a request is active, but keep a clear cancel action.
- Cancel work when the user cancels or leaves the flow, unless the product explicitly models it as a durable background job.
- Ignore late events from an older request after a newer request has replaced it.
- Preserve user-authored input when a request fails; do not silently discard drafts.
- Represent loading, streaming, completed, cancelled, and failed states explicitly in the UI state model.
- Avoid keeping large conversation histories in memory or resending them without a product need.

Use the platform's structured concurrency and networking cancellation mechanisms where available. Cancellation should propagate from UI intent to the app data layer, HTTP transport, backend request, and upstream provider call as far as each layer allows.

## 5. Timeouts, Retries, and Idempotency

Mobile connectivity is intermittent. Define connection, response, and overall deadlines appropriate to the task, and return a useful error when they expire.

Retry carefully:

- Retry transient connection failures and selected server errors only when the operation is safe to repeat.
- Use bounded exponential backoff with jitter for background or automatically retried work; respect server-provided retry guidance where applicable.
- Do not retry authentication, validation, policy, or quota errors as if they were transient.
- Do not automatically replay a generation request after some streamed output has already reached the user. The second answer may differ and can incur duplicate cost. Make the retry a deliberate new attempt or provide server-side resume semantics.
- Attach an idempotency key to submissions that create durable jobs or side effects. The backend should persist and enforce the key for an appropriate scope and retention period.

Idempotency prevents duplicate processing only when the server implements it. A client-generated request ID by itself does not make an operation idempotent.

## 6. Quotas, Abuse Resistance, and Cost

Apply limits on the backend, where the client cannot bypass them. Depending on the product, enforce per-user and per-tenant request rates, input-size limits, output budgets, concurrency limits, and daily or monetary usage budgets. Return structured, actionable errors for throttling or exhausted quota.

Avoid letting the client choose an unrestricted model, token budget, system instruction, or provider URL. The backend should map allowed app tasks to server-managed configurations and record enough operational metadata to control cost and diagnose failures.

Product-specific limits should reflect measured quality, latency, and cost. A global hard-coded number in the mobile client is not an enforcement mechanism.

## 7. Privacy and Data Minimization

Before sending context to a cloud model:

1. Make clear what information is sent and why.
2. Send only the information required for the task.
3. Apply account and tenant access checks before assembling private context.
4. Redact or exclude secrets and unnecessary identifiers.
5. Define retention, deletion, and provider data-handling expectations.
6. Avoid logging raw prompts, completions, retrieved records, credentials, or sensitive tool arguments by default.

Transport encryption protects data in transit; it does not determine how the backend or provider stores or uses the data. Treat privacy as an end-to-end data lifecycle requirement. See the [AI security and privacy roadmap](./README.md) and the [production evaluation and observability guide](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md).

## 8. Failure UX and Graceful Degradation

AI is an optional dependency from the user's perspective, even when it is a core feature. Plan for unavailable networks, backend outages, provider errors, rate limits, invalid model output, and responses that do not meet quality requirements.

Useful fallback behavior may include:

- Keep the original user input and offer a retry.
- Let the user switch to a non-AI workflow or edit the result manually.
- Show a clear offline or temporary-unavailability state without implying the task completed.
- For safety-sensitive or consequential operations, require deterministic validation and explicit user confirmation.

Do not silently substitute a different model or weaker policy if that changes the product's privacy, quality, or cost characteristics.

## 9. Integration Checklist

- [ ] Provider credentials exist only in trusted server-side configuration.
- [ ] The user is authenticated and every private-data access is authorized server-side.
- [ ] The client contract is app-owned, versionable, and validates inputs and outputs.
- [ ] Requests have bounded input, output, concurrency, and time budgets.
- [ ] Streaming handles cancellation, truncation, malformed events, and late responses.
- [ ] Retries are bounded and avoid duplicate charges or actions.
- [ ] Durable tasks use server-side job state rather than a fragile foreground connection.
- [ ] Privacy disclosures, retention, logging, and deletion behavior are defined.
- [ ] The UI handles errors, offline states, manual edits, and non-AI alternatives.
- [ ] Quality, latency, provider errors, usage, and user outcomes are measured without collecting sensitive content by default.

## Interview Follow-Ups

**Why not call the model provider directly from the app?**  
A backend protects provider credentials and centralizes user authorization, quotas, configuration, policy, and observability. A direct integration may be reasonable for a constrained prototype or a provider-supported public-client flow, but it must not expose a reusable secret or bypass required access controls.

**What happens if the user cancels while tokens are streaming?**  
Cancel the client request, stop rendering, and propagate cancellation upstream where supported. Treat cancellation as best-effort and avoid automatically restarting the request.

**Would you retry a request after a partial answer was shown?**  
Not transparently. A new generation may produce different content and additional cost. Mark the response as interrupted and let the user explicitly retry, or use server-supported resume semantics.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
