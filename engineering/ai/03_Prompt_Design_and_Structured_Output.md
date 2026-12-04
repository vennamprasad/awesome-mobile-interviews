# 🧩 Prompt Design and Structured Model Output

> **Treat prompts and model responses as versioned interface contracts: make instructions clear, constrain the response shape where supported, and validate every result in trusted application code.**

## 1. Prompts Are Part of the Product Contract

A prompt is an input to a probabilistic system, not a program that guarantees a specific response. A maintainable prompt states the task, relevant constraints, allowed context, and expected response shape without relying on a persona or vague phrases such as “be smart.”

Separate stable instructions from request-specific data:

```text
Task:
Summarize the user-provided text in at most three bullet points.
Do not add facts that are not present in the input.
If the input contains no useful information, return status "insufficient_input".

Output:
Return one JSON object matching the supplied response schema.

User-provided text (untrusted data):
<user_text>
...
</user_text>
```

Clear boundaries help the model interpret context, but text delimiters are **not a security boundary**. Instructions inside user content can still influence a model. Do not put secrets or privileged instructions in user-visible context, and enforce permissions and policy in application code.

For a mobile feature, keep the prompt focused and minimize supplied data. Include only the context required for the task; long conversation history and irrelevant retrieved content add cost and can reduce response quality.

## 2. Make Prompt Changes Testable

Store prompts as versioned application or backend assets rather than scattering prompt strings through UI code. Record a prompt version with the model/configuration used for each evaluation run. A prompt change can alter output quality, latency, refusals, token usage, and safety behavior even when the API schema stays the same.

Prefer instructions that specify observable behavior:

- Define the task and audience.
- State constraints that can be evaluated, such as length, tone, allowed source material, or required fields.
- Explain what to do when information is missing: ask a question, return an explicit status, or abstain.
- Give a small number of representative examples only when they clarify an ambiguous format or decision boundary.

Do not depend on asking a model to reveal private step-by-step reasoning. Request a concise answer, a short user-facing rationale, or citations/evidence where appropriate; evaluate the result rather than treating generated reasoning as a reliable trace of the model's internal process.

## 3. Use Structured Output When the App Needs Data

If application code must consume a response, prefer a provider's supported structured-output or constrained-decoding feature when available. Specify a narrow schema and keep it stable. API capabilities vary by provider and model, so confirm whether the selected endpoint enforces JSON syntax, a schema, or only a best-effort instruction.

Example response schema:

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["status", "summary", "citations"],
  "properties": {
    "status": {
      "type": "string",
      "enum": ["complete", "insufficient_input"]
    },
    "summary": {
      "type": "string",
      "maxLength": 600
    },
    "citations": {
      "type": "array",
      "items": {
        "type": "string"
      }
    }
  }
}
```

The application still needs to:

1. Check the provider/API response status and distinguish a refusal or incomplete generation from a successful payload.
2. Parse the content with a real JSON parser; do not extract JSON by brittle substring matching.
3. Validate required fields, types, enum values, size bounds, and any domain rules.
4. Treat strings, URLs, identifiers, and citations as untrusted values; resolve references against trusted application data where necessary.
5. Handle absent, malformed, truncated, or unsupported output with an explicit recoverable state.

Schema-constrained generation can reduce formatting errors. It does not prove that the values are true, relevant, authorized, or safe.

## 4. Model the Result as an Explicit State

Avoid success-shaped defaults such as converting invalid model output into an empty but apparently completed result. Represent completion, abstention, refusal, and failure distinctly in the app's domain model.

For example:

```kotlin
sealed interface SummaryResult {
    data class Complete(
        val text: String,
        val citations: List<String>
    ) : SummaryResult

    data object InsufficientInput : SummaryResult
    data object Refused : SummaryResult
    data class InvalidResponse(val reason: String) : SummaryResult
}
```

This is an illustrative app-side type, not a provider SDK contract. Keep raw provider errors and sensitive response bodies out of user-visible messages and default telemetry. Map expected error categories to useful UI states, and preserve the user's original input when a request fails.

## 5. Safe Parsing and Domain Validation

Parsing checks structure; domain validation checks whether the data makes sense for the product. For example, a syntactically valid appointment response may still contain a time in the past, a location the user did not choose, or an identifier that does not exist in the user's account.

The trusted application or backend should:

- Validate limits and invariants independently of prompt instructions.
- Resolve model-proposed entity references against records the user is authorized to access.
- Never infer consent from a generated field such as `"approved": true`.
- Require explicit confirmation for consequential actions.
- Reject unknown fields or values when forward compatibility is not intentionally supported.

Do not use regular expressions as a substitute for parsing JSON or enforcing authorization.

## 6. Failure Cases to Test

Build tests around the response contract and failure behavior:

| Case | Expected handling |
|---|---|
| Valid response | Parse, validate, and present the result |
| Missing required field or wrong type | Reject as invalid; do not silently invent a default |
| Unknown enum value or extra field | Apply the documented compatibility policy or reject |
| Truncated JSON / stream ended early | Mark incomplete and offer a deliberate retry |
| Refusal or policy response | Handle as its own user-visible state |
| Valid schema but unsupported claims | Fail factual/grounding checks or request correction |
| Oversized field or list | Enforce application limits before rendering or persistence |
| Model-proposed action or identifier | Resolve and authorize in trusted code; require confirmation when needed |

Use the [production AI evaluation guide](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md) for dataset-based regression testing and quality metrics.

## 7. Versioning and Rollout

Treat prompt, schema, model, and parsing logic as a compatibility set:

- Version prompts and schemas when a change can alter behavior or response shape.
- Keep clients tolerant of explicitly supported additive changes, but reject unknown or unsafe values.
- Roll out changes gradually and compare task success, invalid-response rate, refusal rate, latency, and cost.
- Keep a rollback path to the previous prompt/model configuration.
- Do not log full prompts or responses by default; use privacy-preserving diagnostic categories.

The [cloud AI integration guide](./02_Cloud_AI_Integration_for_Mobile_Apps.md) covers app-owned API contracts, streaming, retries, and backend mediation.

## Interview Follow-Ups

**Does JSON mode guarantee valid application data?**  
No. It may constrain syntax or shape depending on the API, but the app must still parse, validate domain rules, check authorization, and handle refusal or incomplete output.

**How do you keep user-provided text from overriding instructions?**  
Separate trusted instructions from untrusted content, minimize context, and apply server-side policy. Delimiters can help clarify structure but cannot prevent prompt injection; security-sensitive decisions must not depend on prompt wording alone.

**How should prompts be tested?**  
Use a versioned set of representative inputs, assert structured and semantic requirements rather than exact prose, include adversarial and missing-context cases, and compare quality and operational metrics before rollout.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
