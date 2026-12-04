# 🧪 Evaluating and Operating Production AI Features

> **A practical guide to measuring AI feature quality, monitoring mobile-specific reliability, and safely improving prompts, retrieval, and models after release.**

## Why AI Features Need Their Own Quality Strategy

Traditional application tests usually assert deterministic outputs. Generative AI is probabilistic: the same request can produce different wording, and a response that is fluent can still be incorrect, irrelevant, unsafe, or too slow.

Treat an AI feature as a pipeline with measurable stages, not as a prompt that is “good enough”:

```text
User input
  -> input validation and privacy controls
  -> retrieval or context assembly (optional)
  -> model request
  -> output parsing and policy checks
  -> user-visible response or confirmed tool action
```

Define what success means for the user before choosing a model or metric. A support-answer feature might require correct citations and a useful abstention when sources are missing. A summarizer might prioritize coverage and factual consistency. A writing assistant may allow stylistic variation but must preserve user-provided facts.

## Build a Versioned Evaluation Set

Create a small, representative dataset from product requirements and reviewed examples. Include common requests, ambiguous inputs, edge cases, languages and locales, long inputs, missing context, adversarial content, and cases where the system should refuse or ask a clarifying question.

Keep evaluation data free of secrets and unnecessary personal data. Use synthetic or redacted examples where possible, and restrict access to any approved sensitive dataset.

An example JSONL row:

```json
{"id":"refund-policy-ambiguous","input":"Can I get my money back?","context":"Refunds are available within 30 days for unused plans.","expect":{"must_include":["30 days"],"must_not_claim":["automatic approval"],"should_abstain":false}}
```

Prefer assertions about meaning, required facts, citation support, schema validity, and safe behavior over exact string matches. Exact matching is appropriate for deterministic transforms and structured fields, but brittle for open-ended prose.

Version the evaluation set alongside the prompt, retrieval configuration, tool schemas, and model identifier. When any of those change, run the same regression set and compare results with the last known-good version.

## Evaluate Each Stage

| Stage | Useful checks | Example metrics |
|---|---|---|
| Input and policy | Invalid or oversized input handling, injection resistance, correct refusal or clarification | Validation failure rate, policy violation rate |
| Retrieval (RAG) | Relevant sources appear in the retrieved set; filters respect user and tenant access | Recall@k, MRR, nDCG, unauthorized retrieval count |
| Generation | Required facts are supported by context; answer is useful and appropriately uncertain | Human-rated correctness, groundedness, answer relevance, abstention quality |
| Structured output | Response parses and satisfies the expected schema | Parse rate, schema pass rate |
| Tool use | Only registered tools are selected; arguments are valid; confirmation gates are respected | Valid tool-call rate, unauthorized action count |
| End-to-end experience | User completes the task within acceptable time and without repeated attempts | Task completion, abandonment, latency, user corrections |

Retrieval metrics do not prove that the generated answer is correct. Likewise, a schema-valid response is not necessarily safe or useful. Measure the stages independently and test the complete user journey as well.

Automated graders can speed up regression checks, but they are imperfect. Calibrate model-based judges against human-reviewed examples, inspect disagreement, and do not use a judge as the only release gate for high-impact decisions.

## Use Layered Tests

1. **Unit tests:** Validate input limits, context assembly, access filters, parser behavior, schema validation, timeout handling, and safe fallback behavior without calling a model.
2. **Offline evaluations:** Run a fixed dataset against a pinned prompt/model/configuration and compare the results to a baseline.
3. **Integration tests:** Exercise the model-provider adapter, streaming, cancellation, retries, and structured response parsing with a stub or deterministic test server.
4. **Human review:** Review representative outputs, known failure cases, and changes to policies or user-facing behavior.
5. **Controlled rollout:** Use a feature flag or staged rollout, and compare task success and guardrails before widening access.

Keep test inputs and expected checks reviewable. A passing aggregate score can hide a regression in a critical slice, so break down results by task type, language, model, and relevant user cohort.

## Mobile Runtime and Product Observability

Measure the full interaction, including client and server time:

- **Experience:** time to first useful output, total response latency, cancellation rate, retries, task completion, and user corrections.
- **Reliability:** provider errors, timeouts, parse failures, empty responses, and fallback usage.
- **RAG:** retrieval latency, empty retrievals, stale-index indicators, and citation coverage.
- **Cost and resource use:** tokens or provider units per completed task, downloaded model size, on-device memory, battery, and thermal impact.
- **Safety:** refusal and escalation rates, policy violations, and unauthorized tool attempts.

For streamed responses, distinguish time to first token from time to a complete, validated answer. Provide cancellation and retry controls, preserve drafts where appropriate, and never execute a tool action from a partial response.

Use privacy-preserving telemetry. Avoid recording raw prompts, completions, retrieved documents, access tokens, or sensitive tool arguments by default. Prefer aggregate metrics, redacted error categories, short-lived diagnostic identifiers, explicit consent where needed, and documented retention limits.

## Release and Regression Checklist

- [ ] The feature has a written success definition and known failure modes.
- [ ] The evaluation set covers ordinary, ambiguous, missing-context, and unsafe inputs.
- [ ] Critical factual claims are checked against trusted context or source citations.
- [ ] Output parsing, authorization, and tool confirmation are enforced by application code, not trusted to the model.
- [ ] Baseline and candidate results are compared by important slices, not only one overall score.
- [ ] Latency, error, cost, privacy, and task-success guardrails are defined for the product.
- [ ] A staged rollout, kill switch, and last-known-good prompt/model configuration are available.
- [ ] Monitoring excludes sensitive content unless collection is explicitly justified and governed.

## Interview Follow-Ups

**How do you test an LLM feature when the output is nondeterministic?**  
Use a versioned set of representative cases, assert semantic constraints and safety properties rather than exact prose, measure critical slices, and combine automated evaluation with human review.

**Why isn't an LLM judge enough?**  
Judges can be inconsistent or share the same blind spots as the system being evaluated. Calibrate them against human labels, inspect disagreement, and retain deterministic checks for schemas, access control, and tool authorization.

**What would you monitor after rollout?**  
Task completion and correction rates alongside latency, errors, cost, retrieval quality, fallback behavior, and safety guardrails—without logging sensitive user content by default.
