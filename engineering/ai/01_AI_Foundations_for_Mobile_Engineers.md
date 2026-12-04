# 🤖 AI Foundations for Mobile Engineers

> **A practical introduction to machine learning and language-model concepts, with a mobile engineer's focus on product boundaries, runtime trade-offs, and reliable behavior.**

## 1. A Useful Mental Model

Artificial intelligence is a broad term for systems that perform tasks associated with human intelligence. Machine learning (ML) is a set of techniques where a system learns patterns from data. Deep learning uses multi-layer neural networks; large language models (LLMs) are deep-learning models trained to process and generate language.

For app engineers, the important distinction is not the label. It is which component is responsible for each decision:

- **Application code** should own permissions, authorization, validation, durable state, and irreversible actions.
- **Models** can classify, summarize, extract, rank, translate, or generate likely outputs from their inputs.
- **Backend services** can provide shared data, account-aware access, model routing, and centralized policy enforcement.

Treat model output as untrusted input. A confident or well-written response is not proof that it is correct.

## 2. Core Concepts

### Tokens and context windows

Language models process token IDs, not words or characters directly. A token may represent a whole word, part of a word, punctuation, or another piece of text. The model's **context window** is the bounded amount of input and generated content it can consider in one request.

This matters in mobile products because long chat histories, retrieved documents, and large tool descriptions increase latency and cost and may exceed the context limit. Send the relevant context, not every piece of data the app has.

### Inference, training, and fine-tuning

- **Training** adjusts model parameters using a dataset and substantial compute. App teams typically consume models rather than train foundation models.
- **Fine-tuning** further trains a model for a narrower behavior or domain. It is not a substitute for current private data or access control.
- **Inference** is running a trained model on an input to produce an output. It can happen on a server or on the device.

For many product features, better instructions, retrieval, constrained output, or a smaller task-specific model may be more appropriate than fine-tuning.

### Generation is probabilistic

Many generative models select output tokens from probability distributions. Sampling settings can influence variation, but they do not guarantee correctness. Even when configured for low variation, responses should be validated against application requirements.

Use deterministic code for deterministic jobs: parsing, calculations, permissions, business rules, and state transitions. Use a model when interpreting flexible input or generating useful language adds product value.

### Embeddings are not generated answers

An **embedding** is a numeric representation of an item, often text, intended to capture useful semantic relationships. Similarity search compares embeddings to retrieve potentially relevant items. An embedding is not a summary, a database record, or proof that two items have identical meaning.

Embeddings commonly support search and retrieval-augmented generation (RAG). For a deeper RAG workflow, see the [AI engineering overview](../emerging-tech/04_AI_Engineering_Skills.md) and the existing [production evaluation guide](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md).

### Models have capabilities and limits

Depending on the model, inputs and outputs may include text, images, audio, or other structured modalities. A model's supported context, modality, output format, and runtime constraints depend on its implementation and deployment. Verify those capabilities for the model and API you choose rather than assuming all LLMs behave alike.

Model knowledge can be incomplete or out of date. Provide current, authorized information through an appropriate data path, and design what the product does when evidence is missing.

## 3. Choose the Right Technique

Start with the user problem and simplest adequate technique:

| Need | Consider | Important check |
|---|---|---|
| Fixed business rule or exact transformation | Ordinary application code | Can it be expressed clearly and tested deterministically? |
| Recognize a known class, object, or signal | Task-specific ML or platform API | Is accuracy sufficient for the actual device, language, and environment? |
| Search a user's or organization's changing content | Keyword or semantic retrieval; possibly RAG | Are access filters applied before content reaches the model? |
| Explain, summarize, or transform flexible text | Generative model | How will correctness, uncertainty, and failure be handled? |
| Choose among app capabilities to fulfill a goal | Bounded tool-calling workflow | Does trusted app code validate and authorize every action? |

These approaches can be combined. For example, application code can retrieve authorized help articles, ask a model to draft a response grounded in those articles, validate the response shape, and present citations for user review.

## 4. Cloud, On-Device, or Hybrid?

There is no universally best inference location. Decide using product requirements and measurements on representative devices and networks.

| Consideration | Cloud inference | On-device inference |
|---|---|---|
| Model capacity and updates | Can use centrally managed models and update behavior without shipping a new binary | Constrained by device memory, storage, hardware, and shipped/downloaded model version |
| Network | Requires a network path unless a separate offline mode exists | Can work offline after the model is available |
| Latency | Includes network and service time; varies with connectivity and load | Avoids network round trips, but model execution can still be slow |
| Privacy | Data leaves the device; requires data minimization, transport protection, access controls, and clear disclosures | Data can remain local, but local storage, backups, logs, and permissions still matter |
| Cost and battery | Service usage has ongoing infrastructure cost; radio use also affects battery | No per-request cloud inference charge, but consumes local CPU/GPU/NPU, memory, and battery |
| Consistency | Centralized model and policy management | Behavior may vary by device capability and installed model version |

A **hybrid** design may use local inference for immediate or offline tasks and a backend for larger models or shared knowledge. Make the boundary explicit to users and avoid silently sending sensitive on-device data to a service.

For existing platform and runtime detail, see [On-Device ML](../emerging-tech/01_On_Device_ML.md) and [Local LLMs & SLMs](../growth-and-internals/06_Local_LLMs_On_Device.md).

## 5. A Mobile AI Request, End to End

```text
User action
  -> app validates input and obtains only necessary context
  -> chosen runtime receives a bounded request
  -> model returns an output or structured proposal
  -> app parses and validates it
  -> app applies policy and authorization
  -> UI presents the result, uncertainty, and next action
```

Keep application responsibilities outside the model:

- Do not let generated text grant permissions or bypass account authorization.
- Do not execute arbitrary model-generated code or treat a tool proposal as user consent.
- Validate structured output against a schema and handle invalid or partial responses.
- Use explicit user confirmation for consequential actions.
- Support cancellation, timeouts, retry limits, and a useful non-AI fallback.

For agent execution and tool boundaries, read [Agentic Mobile Systems](../growth-and-internals/08_Agentic_Mobile_Systems_and_On_Device_Tool_Use.md). For evaluation and release practices, see [Production AI Evaluation & Observability](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md).

## 6. Questions to Answer Before Building

1. What user task improves, and how will success be measured?
2. Is an ML model necessary, or can ordinary code solve the task more reliably?
3. What data is sent to the model, where is inference performed, and how long is data retained?
4. What does the app do when the model is unavailable, wrong, slow, or unsure?
5. Which outputs must be structured, cited, reviewed, or confirmed?
6. What are the latency, cost, battery, memory, and accessibility constraints?
7. How will quality regressions be detected before and after release?

## Interview Follow-Ups

**When would you use RAG instead of fine-tuning?**  
Consider RAG when the model needs access to changing or permission-scoped information at request time. Fine-tuning is more appropriate for changing learned behavior or style, and neither approach replaces authorization or output evaluation.

**Does on-device AI automatically guarantee privacy?**  
No. Inference may stay local, but prompts and outputs can still leak through logs, backups, analytics, or other app behavior. Privacy depends on the full data lifecycle.

**How do you make a model-powered feature reliable?**  
Keep critical rules in deterministic code, bound model inputs and actions, validate outputs, define fallback behavior, test representative cases, and monitor quality and reliability after rollout.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
