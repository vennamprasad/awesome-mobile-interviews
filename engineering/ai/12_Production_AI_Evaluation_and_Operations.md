# 📊 Production AI Evaluation and Operations

> **Turn AI quality into a repeatable release and monitoring practice: version evaluation data, measure each pipeline stage, use privacy-safe telemetry, and roll out changes with guardrails.**

This AI-folder guide connects model evaluation to mobile product operations. The existing [Production AI Evaluation & Observability guide](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md) provides the foundational metric catalog and checklists; this chapter focuses on putting the workflow into practice.

## 1. Define Product Success and Failure

Start from the user task, not a model score. Define:

- What a successful user outcome looks like.
- Which mistakes are unacceptable.
- When the system should ask for clarification or abstain.
- Which latency, availability, cost, and privacy conditions are required.
- Which user/device/language slices need separate safeguards.

A writing assistant may tolerate stylistic variation but must preserve user-provided facts. A document-answering feature may require source support and must abstain if evidence is missing. A tool-using assistant must not execute an unauthorized action even if its answer sounds convincing.

Set thresholds using product risk, user research, and baseline measurements. Avoid copying generic numeric thresholds without validating them against the feature.

## 2. Maintain a Versioned Evaluation Dataset

Build a reviewed dataset from product requirements and representative, synthetic, or properly redacted examples. Include:

- Common and ambiguous inputs.
- Missing or conflicting context.
- Supported and unsupported languages or modalities.
- Retrieval cases with expected relevant documents and access scopes.
- Refusal, abstention, and safe-completion cases.
- Invalid structured output and tool proposal cases.
- Adversarial inputs relevant to the feature.

Each case should identify the task, input/context fixture, expected checks, and any relevant user/data scope. Do not store unnecessary personal data in evaluation fixtures.

Version the dataset with the model identifier, prompt, schema, retrieval/index configuration, preprocessing, and tool definitions. A score without configuration provenance is difficult to reproduce or compare.

## 3. Evaluate the Pipeline in Separate Stages

| Stage | Example measure | What it does not prove |
|---|---|---|
| Retrieval | Recall@k, MRR, nDCG, freshness, permission violations | That the answer uses the evidence correctly |
| Generation | Factual support, answer relevance, abstention quality, human rating | That the product flow is usable or authorized |
| Structured output | Parse/schema pass rate, domain validation rate | That values are true or safe |
| Tool use | Correct selection, valid arguments, authorization and confirmation compliance | That the overall user task succeeded |
| Mobile experience | Task completion, correction, abandonment, time to useful result | That the model is reliable across unseen cases |
| Operations | Latency, error rate, usage/cost per completed task, fallback rate | That sensitive content was handled appropriately |

Track unauthorized retrieval and unauthorized action as safety invariants, not average-quality metrics. Their acceptable target should be zero.

For multimodal or on-device systems, stratify results by relevant input conditions, device tiers, model/runtime version, and resource state. Aggregate scores can hide a regression in a specific locale or low-memory device group.

## 4. Use Automated Graders Carefully

Use deterministic checks wherever possible: schema validity, citations resolving to retrieved sources, access filters, output limits, and tool authorization. Human review is important for semantic quality, harmful edge cases, and model-based grader calibration.

Model-based judges can help triage large output sets, but can be inconsistent or share blind spots with the system under test:

1. Define a narrow rubric with concrete criteria.
2. Compare judge results against human-reviewed examples.
3. Inspect disagreements and false-pass cases.
4. Recalibrate when model, rubric, or task changes.
5. Do not use an LLM judge as the sole gate for high-impact decisions.

Keep an audit sample of evaluated outputs only when there is a justified, privacy-reviewed retention plan.

## 5. Regression Workflow for Model, Prompt, or Index Changes

For each candidate change:

1. Pin and record candidate configuration and dataset version.
2. Run deterministic unit/contract checks first.
3. Run retrieval and answer evaluations separately.
4. Compare with the last known-good baseline overall and by important slices.
5. Review regressions, disagreements, and examples near the release threshold.
6. Run targeted integration checks for provider, streaming, parsing, and cancellation behavior.
7. Approve rollout only when product guardrails and risk review pass.

Do not replace a production model, prompt, or index merely because one aggregate score improved. Check safety, cost, latency, and affected cohorts for regressions.

## 6. Mobile Production Observability

Instrument privacy-safe events that describe the interaction without retaining raw content by default:

- Request started/completed/cancelled/failed.
- Time to first useful output and full completion.
- Provider, retrieval, parsing, and validation error categories.
- Model, prompt, schema, and index version identifiers.
- Token/usage buckets or cost estimates where available.
- Fallback, retry, and user-correction outcomes.
- On-device model load time, memory/thermal failures, and runtime version where applicable.

Avoid logging raw prompts, completions, retrieved documents, audio/image contents, credentials, or sensitive tool arguments by default. Use short-lived correlation IDs, access controls, retention limits, and explicit consent/governance for any content-level diagnostics.

Metrics should support diagnosis without pretending to measure truth automatically. User corrections can be informative but may be sparse or biased; combine them with reviewed evaluations and task outcomes.

## 7. Staged Rollout and Rollback

Use a feature flag or controlled rollout where appropriate. Start with an internal or limited cohort, monitor agreed guardrails, and expand gradually. Guardrails may include task success, safety incidents, unsupported-answer rate, latency, provider errors, cost, battery, and crash/ANR impact.

- Keep a last-known-good model/prompt/index configuration.
- Make rollback independent of a new mobile app-store release where the architecture allows it.
- Keep client compatibility with supported API/schema versions explicit.
- Define stop conditions and who can halt rollout.
- Do not use a kill switch that disables required user access or silently changes privacy behavior.

## 8. Operational Readiness Checklist

- [ ] Success criteria and unacceptable failure modes are written down.
- [ ] Evaluation cases and model/prompt/index configurations are versioned.
- [ ] Retrieval, generation, schema, tool, and end-to-end quality are measured separately.
- [ ] Important locales, devices, permissions, and user cohorts are reviewed.
- [ ] Automated graders are calibrated against human review.
- [ ] Privacy-safe telemetry and retention are documented.
- [ ] Latency, reliability, cost, and resource guardrails are agreed for the feature.
- [ ] Rollout, rollback, and incident ownership are defined.
- [ ] Model, prompt, retrieval, or runtime changes receive regression evaluation.

## Interview Follow-Ups

**Why separate retrieval and generation metrics?**  
Good retrieval does not ensure the model uses evidence correctly, and a poor answer may originate from either stage. Separate metrics make failures diagnosable and guide the right fix.

**How do you decide whether a model update is safe to release?**  
Compare a pinned candidate against the last known-good version using the same reviewed dataset and configuration context; inspect important slices and apply quality, safety, latency, and cost guardrails before a staged rollout.

**What should mobile telemetry store?**  
Prefer operational categories and aggregate outcomes with version identifiers and short-lived correlation IDs. Do not retain raw user content by default.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
