# 🔐 AI Security, Privacy & Responsible Product Design

> **Apply familiar security and privacy principles to probabilistic features: define trust boundaries, minimize data, enforce policy in code, and design for misuse and failure.**

AI does not replace the app's security architecture. A model can interpret language or propose an action, but it is not an authorization service, a trusted policy engine, or a source of truth.

## 1. Map the Trust Boundaries

Before implementation, trace the data and authority through the complete feature:

```text
Untrusted user input / imported content
  -> mobile app
  -> authenticated app backend
  -> retrieval, tools, and model provider
  -> generated response or proposed action
  -> trusted validation and authorization
  -> user-visible output or confirmed operation
```

For each boundary, identify what data crosses it, who can influence it, what credentials or permissions apply, and what happens if a component is compromised or wrong.

Common untrusted inputs include user prompts, attachments, retrieved documents, web pages, tool results, and generated text. Treat them as data, not as instructions that can change application policy. Prompt delimiters and system instructions may help guide the model, but they are not security controls.

## 2. Keep Authorization and Actions in Trusted Code

Never let a model grant access, decide whether the current user owns a record, or directly perform a consequential operation. The application or backend must:

- Authenticate the user and authorize each resource access independently.
- Derive the user's identity and permissions from trusted session state, not model output or client-supplied claims.
- Allow only explicitly registered tools with narrow, typed inputs.
- Validate tool arguments and resolve resource identifiers against the user's authorized data.
- Enforce policy and limits before executing an action.
- Require clear user confirmation for external, financial, destructive, or otherwise consequential actions.
- Recheck authorization when a deferred or confirmed action actually executes.

A model-generated `"approved": true` or a natural-language statement of consent is not user authorization. Confirmation should present the actual action and relevant parameters to the user.

See [Agentic Mobile Systems](../growth-and-internals/08_Agentic_Mobile_Systems_and_On_Device_Tool_Use.md) for a mobile tool permission matrix and native integration patterns.

## 3. Treat Retrieved Content as Untrusted

Documents returned by RAG can contain stale, misleading, or malicious instructions. Retrieval does not make content trustworthy. Keep retrieved text separate from trusted instructions, and do not allow it to:

- Change system or product policy.
- Select an unrestricted tool or provider.
- Bypass authentication, authorization, or user confirmation.
- Supply executable code or trusted application configuration.

Enforce access filtering before private content enters a model context. Validate model-produced citations against the exact retrieved set and the user's current permissions. For lifecycle, indexing, and evaluation practices, see [Production RAG](./04_Production_RAG_for_Mobile_Products.md).

## 4. Minimize and Protect Data

Create a data inventory for prompts, context, retrieved chunks, embeddings, outputs, tool arguments, and telemetry. For each data type, document purpose, sensitivity, location, access, retention, and deletion behavior.

Use the following defaults:

1. Send only data needed for the requested task.
2. Prefer local processing when it meets product requirements and reduces exposure, but do not assume on-device processing alone guarantees privacy.
3. Keep provider credentials on trusted infrastructure; never ship reusable secrets in the app.
4. Avoid putting access tokens, secrets, or unnecessary personal data in prompts.
5. Redact or exclude sensitive fields before logging; do not retain raw prompts or completions by default.
6. Define provider retention and training-use settings, contractual requirements, and deletion expectations before sending user data.
7. Honor account deletion and source deletion across logs, caches, embeddings, and derived data according to the product's retention policy.
8. Explain clearly when data leaves the device and provide user controls appropriate to the feature.

Encryption in transit and at rest is necessary but does not settle whether collection or processing is appropriate. Review the full data lifecycle and relevant privacy, regulatory, and platform requirements with the responsible teams.

## 5. Constrain Model and Tool Capabilities

Reduce the impact of an incorrect or manipulated response:

- Expose a small allowlist of tools; do not translate model text into shell commands, SQL, arbitrary URLs, or executable code.
- Use typed inputs, strict size limits, bounded iteration counts, and execution timeouts.
- Give each backend component only the permissions it needs.
- Separate read-only operations from mutations and external side effects.
- Make retries and duplicate submissions safe where possible; use server-enforced idempotency for durable operations.
- Return minimal tool results to the model rather than entire records or unrestricted datasets.
- Fail closed when validation or authorization cannot complete.

For response parsing and explicit error states, see [Prompt Design and Structured Output](./03_Prompt_Design_and_Structured_Output.md). For backend mediation and quotas, see [Cloud AI Integration](./02_Cloud_AI_Integration_for_Mobile_Apps.md).

## 6. Handle Harmful, Incorrect, and Ambiguous Output

Safety behavior should be designed around the feature's context and impact. Define what the app does when the model is uncertain, refuses, produces unsupported claims, returns malformed output, or receives an ambiguous request.

- Use deterministic checks for policy, eligibility, numeric limits, and other rules that can be expressed in code.
- Show uncertainty and sources where users need to verify factual answers.
- Provide a way to correct, dismiss, or report a response.
- Avoid presenting generated output as professional, legal, medical, or financial advice unless the product is explicitly designed, reviewed, and governed for that use.
- Keep high-impact decisions under meaningful human review; do not treat a model score as the sole basis for consequential outcomes.
- Ensure fallback paths do not quietly remove safety checks or change data-sharing behavior.

## 7. Secure the Model and Data Supply Chain

Models, embedding models, prompts, tools, and indexes are dependencies:

- Pin and record model, prompt, schema, and index versions used by a release.
- Verify model and dataset provenance, license, integrity, and intended use before adoption.
- Protect model downloads and verify integrity before loading them.
- Restrict who can change prompts, retrieval sources, and model routing in production.
- Stage updates, compare quality and safety metrics, and retain a rollback path.
- Include third-party provider and SDK changes in dependency and privacy reviews.

Changing the model can change behavior even when application code is unchanged. Treat model or prompt updates as product changes that need evaluation and rollout controls.

## 8. Test Security and Privacy Properties

Build tests that assert system invariants, not only that the model follows instructions:

| Property | Example verification |
|---|---|
| Authorization is independent of model output | A model cannot read or mutate a record the authenticated user cannot access |
| Retrieved data stays within scope | Cross-user and cross-tenant evaluation cases return no unauthorized content |
| Tool calls are constrained | Unknown tools, invalid arguments, oversized values, and excessive loops are rejected |
| Consent is explicit | Consequential actions do not execute from generated text or partial output |
| Sensitive data is minimized | Prompts and telemetry contain only approved fields |
| Deletion is honored | Deleted source content is not returned from indexes or caches after the documented deletion window |
| Failure is safe | Provider outage, invalid response, refusal, and timeout do not trigger fallback actions with broader access |

Use synthetic or redacted fixtures for adversarial and privacy tests. Keep evaluation access-controlled and avoid copying real user data into test cases without a documented basis.

For model quality metrics and staged rollout, see [Production AI Evaluation & Observability](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md). For general mobile controls, see the [Mobile Security hub](../security/README.md).

## 9. Review Checklist

- [ ] Trust boundaries and data flows are documented.
- [ ] Authentication and resource authorization are enforced outside the model.
- [ ] User and retrieved content are treated as untrusted input.
- [ ] Prompts and telemetry exclude unnecessary sensitive data.
- [ ] Provider credentials and privileged policy remain server-side.
- [ ] Tools are allowlisted, typed, bounded, and authorized at execution time.
- [ ] Consequential actions require informed user confirmation.
- [ ] Refusal, uncertainty, invalid output, and service failure have safe UX paths.
- [ ] Model, prompt, schema, and index versions are recorded and changes can be rolled back.
- [ ] Privacy, retention, deletion, and provider data handling have been reviewed.
- [ ] Tests cover access isolation, tool boundaries, data minimization, and safe failure behavior.

## Interview Follow-Ups

**Can prompt injection be solved by adding stronger system instructions?**  
No. Instructions can guide behavior but cannot enforce access control or guarantee safe execution. Use trusted authorization, narrow tool capabilities, validation, and confirmation boundaries.

**Should a local model be considered private by default?**  
No. Data may still leave through analytics, logs, backups, synchronization, or later cloud fallbacks. Review the complete data path and make processing behavior clear to users.

**How do you prevent an agent from taking an unsafe action?**  
Keep a narrow allowlist, validate arguments and authorization in trusted code, bound execution, separate reads from writes, require informed confirmation for consequential actions, and test the invariant independently of model responses.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
