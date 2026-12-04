# 🧰 AI Agents and Mobile App Tools

> **Build bounded, auditable tool-use workflows in which the model proposes actions but trusted app code owns authorization, validation, execution, and user consent.**

An agent is a model-driven loop that can select tools, receive observations, and continue toward a goal. On mobile, tools may expose app data or cause external side effects. Keep the loop small and explicit; the model is not a trusted runtime or permission system.

For existing Android/iOS examples and tool-permission patterns, see [Agentic Mobile Systems](../growth-and-internals/08_Agentic_Mobile_Systems_and_On_Device_Tool_Use.md). This guide focuses on the architecture and product invariants that should remain true across providers and platforms.

## 1. Separate Proposal from Execution

Use a flow like:

```text
User goal
  -> model proposes a registered tool and typed arguments
  -> app/backend validates schema, limits, and authorization
  -> user reviews consequential action
  -> trusted code executes the operation
  -> app returns a minimal result to the model or user
```

A tool call is a proposal, not proof of intent or permission. The model must never receive direct access to a database, shell, arbitrary URL fetcher, or unrestricted app APIs.

## 2. Define a Narrow Tool Contract

Each tool should have a stable name, a short purpose, typed bounded inputs, and a clearly defined result. For example:

```json
{
  "name": "create_reminder_draft",
  "arguments": {
    "title": "Call the dentist",
    "due_at": "2026-12-10T09:00:00+05:30"
  }
}
```

The app should reject:

- Unknown tool names or arguments.
- Missing, extra, malformed, or oversized values.
- Resource IDs that do not resolve within the authenticated user's scope.
- Requests outside rate, iteration, or execution-time limits.
- Actions whose required confirmation has not been granted.

Prefer draft-creation tools over immediate external actions. Give the model the minimum result needed to continue; do not return full records, secrets, or unrelated private data.

## 3. Assign Risk and Approval

Classify tools by impact:

| Risk | Example | Typical handling |
|---|---|---|
| Read-only, low impact | Search user-authorized help articles | Enforce authorization, return minimal data, audit where appropriate |
| Reversible local change | Create an editable reminder draft | Show result and offer undo or edit |
| External, destructive, or financial | Send a message, delete data, submit payment | Display exact parameters and require explicit user confirmation before execution |

The right approval policy depends on the action and product context. Biometric authentication is an authentication mechanism, not a replacement for explaining the action and obtaining the appropriate user intent.

Recheck authorization when the operation executes, especially if confirmation is delayed or the user's session or permissions may have changed.

## 4. Bound the Agent Loop

Avoid open-ended autonomous behavior. Define explicit limits and stop conditions:

- Maximum model/tool iterations.
- Per-request time and token/cost budgets.
- Per-tool timeouts, rate limits, and concurrency controls.
- Allowed tools for the current task and user/session.
- A terminal response for success, clarification, refusal, cancellation, or failure.
- A policy for repeated invalid tool calls or no-progress loops.

Do not let the model expand its own tools, permissions, budgets, or system configuration. For long-running work, persist a server-side job with explicit state instead of tying the agent loop to a foreground mobile screen.

## 5. Handle Tool Results as Untrusted Data

Tool output can be stale, malformed, adversarial, or too large. Validate it before adding it to model context. Keep observations concise, structured, and scoped to the task. Avoid echoing secrets or control instructions from retrieved content.

Retrieved documents and user-provided content may contain prompt injection. Delimiters can help clarify context but do not neutralize malicious instructions. Enforce all permissions and safety boundaries in the tool dispatcher, not the prompt.

## 6. Reliability and Idempotency

Tool execution introduces distributed-systems failure modes: the client can disconnect after the server performs an action but before it receives success. For operations with side effects:

- Use server-enforced idempotency keys and store operation status.
- Make retries safe or return the existing operation result.
- Distinguish “not executed,” “execution outcome unknown,” and “completed.”
- Do not report success until the trusted operation confirms it.
- Provide undo or compensation only when the domain safely supports it.

The agent should not blindly repeat an action because it did not receive an observation. Resolve operation status first.

## 7. Test Invariants Without a Live Model

Use deterministic model responses or fake tool proposals to test:

- Unknown tools and invalid parameters are rejected.
- Authorization is checked independently of model output.
- Consequential operations cannot run without confirmation.
- Confirmation applies to the exact action and parameters reviewed.
- Duplicate calls do not duplicate side effects.
- Cancellation, timeout, sign-out, and permission changes stop or invalidate pending work.
- Malicious user/retrieved text cannot grant additional tool capability.
- Loop, latency, and cost limits always terminate the workflow.

Separately evaluate model tool selection accuracy with a versioned test set. See [Testing AI Features](./07_Testing_AI_Features_in_Mobile_Apps.md) and [Production AI Evaluation](./12_Production_AI_Evaluation_and_Operations.md).

## 8. Production Checklist

- [ ] Tools are allowlisted, typed, narrow, and versioned.
- [ ] Authentication and resource authorization run in trusted code.
- [ ] Risky actions require informed confirmation of exact parameters.
- [ ] Tool outputs are minimized and validated before reuse.
- [ ] Agent loops have time, iteration, and cost bounds.
- [ ] Side effects use server-enforced idempotency and track ambiguous outcomes.
- [ ] Cancellation and permission changes invalidate pending proposals.
- [ ] Logs do not capture sensitive prompts, tool arguments, or full tool results by default.
- [ ] Tests assert security invariants independently of model behavior.

## Interview Follow-Ups

**Why not let the model call platform APIs directly?**  
The model is probabilistic and its output is untrusted. A constrained dispatcher can validate arguments, enforce authorization, apply policy, and require confirmation before trusted code performs an operation.

**What if the operation succeeds but the response is lost?**  
Track the operation using a server-side idempotency key and status. Query or return the existing result rather than blindly executing a duplicate action.

**How do you defend against prompt injection in retrieved content?**  
Treat retrieved text as untrusted data and enforce permissions and tool policies outside the model. Prompt wording alone cannot establish a security boundary.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
