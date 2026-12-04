# 🧪 Testing AI Features in Mobile Apps

> **Test probabilistic features without making your mobile test suite depend on live model output: keep app behavior deterministic, test quality separately, and exercise real device constraints deliberately.**

AI testing has two related but distinct goals:

1. **Product and client correctness:** Does the app handle requests, events, errors, lifecycle changes, and model output safely?
2. **AI quality:** Are retrieval and generated responses useful, grounded, and appropriate for representative inputs?

Do not make every UI test call a live model. Provider output, latency, availability, and cost are variable, which makes tests slow and nondeterministic. Use controlled fakes for client behavior and a separate evaluation suite for model quality.

## 1. Test at Multiple Layers

| Layer | What to verify | Typical test dependency |
|---|---|---|
| Pure unit | Request validation, response parsing, state reducers, citation resolution, retry policy | In-memory fixtures and fake clock |
| Data/repository | Event ordering, cancellation propagation, error mapping, deduplication | Fake transport or deterministic local server |
| Contract/integration | App-owned API schema, stream event schema, authentication/error envelopes | Backend contract fixture or local mock server |
| UI/component | Loading, streaming, partial response, failure, retry, accessibility semantics | Fake repository |
| Device/system | Backgrounding, process recreation, network changes, keyboard, screen reader, memory pressure | Emulator/device and system controls |
| AI evaluation | Retrieval relevance, grounding, abstention, safety, task success | Versioned evaluation data and reviewed grading |

Keep the AI evaluation set separate from UI fixtures. Link quality regressions to the model/prompt/index version, while client tests assert deterministic product invariants.

## 2. Make the Client Testable

Put model requests behind an application-owned interface rather than calling a provider SDK directly from a screen:

```kotlin
interface AssistantRepository {
    fun streamAnswer(request: AssistantRequest): Flow<AssistantEvent>
}

sealed interface AssistantEvent {
    data object Started : AssistantEvent
    data class TextDelta(val text: String) : AssistantEvent
    data class Sources(val items: List<SourceReference>) : AssistantEvent
    data object Completed : AssistantEvent
    data class Failed(val reason: AssistantFailure) : AssistantEvent
}
```

This is an illustrative app contract, not a provider API. Keep transport events, domain state, and rendered UI state distinct. Use a fake repository that emits specific event sequences so tests can cover ordering, cancellation, and failure without network access.

For example, a test fixture can emit `Started`, two `TextDelta` events, `Sources`, and `Completed`, or it can end with a timeout after one delta. Assert the exact user-visible state, not the implementation's internal call count unless that count is itself a requirement.

## 3. Unit-Test Deterministic Boundaries

Useful unit tests include:

- Input size and required-field validation.
- Parsing valid responses and rejecting malformed, truncated, or schema-invalid output.
- Mapping provider and backend errors into stable app error categories.
- Resolving citations only from the allowed retrieved-source set.
- Ignoring late events for a cancelled or superseded request.
- Retry limits, backoff decisions, and idempotency key reuse for a single durable submission.
- Ensuring a generated tool proposal cannot execute before validation and explicit confirmation.
- Preserving the user's draft after cancellation or failure.

Use representative fixtures for refusals, empty results, invalid citations, unknown schema versions, duplicate events, and oversized output. Avoid assertions on exact free-form wording unless the product requires fixed text.

## 4. Test Streaming and Cancellation

Streaming introduces partial state. Verify that:

- The UI distinguishes connecting, receiving, completed, cancelled, and failed states.
- A partial response is never presented as a completed answer.
- Completion metadata and citations are not inferred from text deltas.
- Duplicate or out-of-order events are handled according to the API contract.
- Cancelling stops rendering and cancels the client request.
- A later event from the cancelled request cannot overwrite a newer response.
- A dropped connection produces an explicit interrupted state, not a false success.
- A deliberate retry starts a new attempt unless the backend defines a resumable request protocol.

Use a controllable fake flow or local test server that can pause between events, close the connection at known points, and emit malformed or duplicated frames. Avoid arbitrary sleeps; use synchronization primitives or a test scheduler.

## 5. Exercise Lifecycle and Network Conditions

AI requests interact with mobile lifecycle and connectivity. Test at least:

- User navigates away while a request is active.
- App backgrounds and returns during a stream.
- Activity or view recreation while the request is pending.
- Process death during a request, verifying the product's documented recovery behavior.
- Wi-Fi/cellular transitions, no connectivity, and a slow or interrupted response.
- User signs out or loses access while a request or action is pending.
- Device is under memory pressure while large responses or on-device models are in use.

Define whether each operation is screen-scoped or durable. Screen-scoped work should usually cancel with its owner; durable work needs backend job state and a client reattachment path. Do not rely on a live stream surviving process death.

## 6. UI, Accessibility, and User Control

Test that:

- Streaming updates do not cause excessive screen-reader announcements; announce meaningful status changes rather than every token.
- Users can cancel, retry, copy, edit, or dismiss results using touch and supported accessibility actions.
- Text wraps and scrolls correctly with large font sizes and long generated content.
- Keyboard, focus, selection, and rotation/resizing behavior remain usable.
- Citations are distinguishable, reachable, and understandable without relying on color alone.
- Errors and abstentions explain what happened and do not imply that a requested action completed.
- The exact action and parameters are visible before confirmation.

Use platform UI testing tools and manual assistive-technology checks where appropriate. See the [mobile testing hub](../testing/README.md) for existing Compose, XCUITest, and Maestro material.

## 7. Test Backend and Provider Boundaries Separately

The mobile app should depend on its own API contract. Test that contract with versioned fixtures and backend integration or contract tests:

- Authentication failures and expired sessions.
- Rate limits, quota exhaustion, and structured server errors.
- Schema evolution and unknown event types.
- Provider timeout, refusal, and unavailable states translated to stable app responses.
- Cancellation propagation and durable-job status where supported.
- Authorization isolation for retrieval and citation resolution.

Use provider sandboxes or a small number of controlled smoke tests for connectivity and provider compatibility. Keep them separate from required fast unit/UI checks, and do not expose credentials to client builds or test artifacts.

## 8. Keep AI Quality Evaluation Independent

Evaluate the model and retrieval pipeline with a versioned set of representative cases:

- Common, ambiguous, and missing-context questions.
- Expected relevant sources and permission-scoped examples.
- Refusal, abstention, and conflicting evidence cases.
- Multiple supported locales and realistic user phrasing.
- Safety and prompt-injection cases appropriate to the product.

Track answer correctness, grounding, citation validity, abstention quality, and task success. Compare changes to the previous model, prompt, or index configuration, and review important slices rather than relying on one aggregate score.

See [Production AI Evaluation & Observability](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md) for evaluation sets, metrics, privacy-preserving telemetry, and rollout guardrails.

## 9. Release Test Checklist

- [ ] Unit tests cover parsing, validation, state transitions, and error mapping.
- [ ] UI tests use deterministic fakes, not live model calls.
- [ ] Streaming tests cover partial output, completion, truncation, duplicate events, and cancellation.
- [ ] Lifecycle tests match whether requests are screen-scoped or durable.
- [ ] User drafts survive expected interruption and failure paths.
- [ ] Citations and tool actions are validated against trusted data and authorization.
- [ ] Accessibility checks cover streaming announcements, large text, focus, and source links.
- [ ] Backend contract tests cover authentication, quotas, schema errors, and provider failures.
- [ ] AI quality evaluations run against a versioned dataset before model/prompt/index changes.
- [ ] Telemetry and test fixtures do not expose real prompts or sensitive user data by default.

## Interview Follow-Ups

**How do you make an LLM-powered UI test deterministic?**  
Inject a fake repository or controlled test server that emits a known sequence of app-owned events. Evaluate real model quality separately with a versioned dataset.

**What should happen when a stream ends after a partial answer?**  
Mark it interrupted, preserve the user's input, and offer an explicit retry. Do not represent partial output as complete or silently regenerate different content.

**How do you test cancellation?**  
Verify the UI stops rendering, the client request is cancelled, late events are ignored, and any backend work is cancelled or expires according to the request's durability contract.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
