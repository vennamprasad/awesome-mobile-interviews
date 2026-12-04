# 🤖 AI Engineering for Mobile Developers

> **A practical, end-to-end learning path for building reliable AI features in Android, iOS, and cross-platform apps—from model and API fundamentals to retrieval, on-device inference, evaluation, and safe product operations.**

AI topics already live in several parts of this handbook. This hub connects that material into a learning sequence and tracks the next chapters to write; it avoids maintaining duplicate copies of existing guides.

## Learning Path

| Step | Topic | Status | Focus |
|---|---|---|---|
| 1 | [AI foundations for mobile engineers](./01_AI_Foundations_for_Mobile_Engineers.md) | Added | Tokens, context windows, model capabilities, embeddings, inference, and choosing a cloud or on-device approach. |
| 2 | [Integrating cloud AI into a mobile app](./02_Cloud_AI_Integration_for_Mobile_Apps.md) | Added | Backend mediation, streaming, cancellation, retries, quotas, latency, cost, privacy, and graceful degradation. |
| 3 | [Prompt design and structured model output](./03_Prompt_Design_and_Structured_Output.md) | Added | Prompt contracts, schema-constrained responses, validation, versioning, and failure handling. |
| 4 | [Production RAG for mobile products](./04_Production_RAG_for_Mobile_Products.md) | Added | Ingestion, chunking, retrieval, reranking, citations, freshness, access control, and separate quality evaluation. |
| 5 | [On-device AI for mobile apps](./10_On_Device_AI_for_Mobile_Apps.md) | Added | Local inference decisions, model packaging and updates, lifecycle, resources, performance, and fallback; linked to platform deep dives. |
| 6 | [AI agents and mobile app tools](./11_AI_Agents_and_Mobile_Tools.md) | Added | Bounded tool contracts, authorization, confirmation, idempotency, prompt injection, and deterministic testing. |
| 7 | [Production AI evaluation and operations](./12_Production_AI_Evaluation_and_Operations.md) | Added | Versioned evaluation workflow, stage-specific metrics, judge calibration, mobile telemetry, rollout, and rollback. |
| 8 | [AI security, privacy, and responsible product design](./05_AI_Security_Privacy_and_Responsible_Design.md) | Added | Threat modeling, untrusted input, data minimization, authorization boundaries, transparency, and safe failure handling. |
| 9 | [Mobile AI assistant system design](./06_Mobile_AI_Assistant_System_Design.md) | Added | End-to-end requirements, architecture, RAG, streaming, state, actions, failure modes, scaling, and evaluation. |
| 10 | [Testing AI features in mobile apps](./07_Testing_AI_Features_in_Mobile_Apps.md) | Added | Deterministic client tests, streaming, cancellation, lifecycle, accessibility, API contracts, and separate AI quality evaluation. |
| 11 | [Multimodal AI for mobile apps](./08_Multimodal_AI_for_Mobile_Apps.md) | Added | Image, audio, camera, and voice capture; preprocessing, consent, device resources, transport, and testing. |
| 12 | [AI UX patterns for mobile apps](./09_AI_UX_Patterns_for_Mobile_Apps.md) | Added | User expectations, progress, uncertainty, citations, correction, consent, accessibility, and interruption handling. |

## Related Deep-Dive Guides

The AI-folder chapters provide a connected path; these related guides contain additional platform- or runtime-specific detail:

- **[AI Engineering & Skills for the AI Era](../emerging-tech/04_AI_Engineering_Skills.md):** introductory RAG, agents, embeddings, prompt examples, and local models.
- **Step 5 — On-device:** [On-Device ML for Mobile Engineers](../emerging-tech/01_On_Device_ML.md) covers Core ML, TensorFlow Lite, MediaPipe, hardware acceleration, and quantization; [Local LLMs & SLMs on Mobile Devices](../growth-and-internals/06_Local_LLMs_On_Device.md) covers runtime and resource details.
- **Step 6 — Agents:** [Agentic Mobile Systems](../growth-and-internals/08_Agentic_Mobile_Systems_and_On_Device_Tool_Use.md) provides Android/iOS tool-use examples and mobile action patterns.
- **Step 7 — Operations:** [Production AI Evaluation & Observability](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md) provides a complementary metric catalog and quality checklist.
- **[Python AI and Edge ML](../python/04-ai-and-edge-ml/README.md):** model conversion and adjacent Python engineering material.

## Content Principles

- Teach AI as part of a complete mobile product flow, including client, backend, and model boundaries.
- Separate deterministic application responsibilities—validation, authorization, privacy, and tool execution—from probabilistic model behavior.
- Explain trade-offs with measurable criteria such as quality, latency, cost, battery, memory, and network availability.
- Use minimal, versioned examples and distinguish illustrative pseudocode from runnable production code.
- Prefer privacy-preserving telemetry and clearly document when user data leaves the device.
- Link to existing platform, security, testing, and backend chapters rather than repeating their full contents.

## Suggested Authoring Order

Start with **[AI and language-model foundations](./01_AI_Foundations_for_Mobile_Engineers.md)**, **[cloud AI integration](./02_Cloud_AI_Integration_for_Mobile_Apps.md)**, **[prompt design and structured output](./03_Prompt_Design_and_Structured_Output.md)**, **[production RAG](./04_Production_RAG_for_Mobile_Products.md)**, and **[AI security and privacy](./05_AI_Security_Privacy_and_Responsible_Design.md)**. Continue with **[on-device AI](./10_On_Device_AI_for_Mobile_Apps.md)**, **[agents and tools](./11_AI_Agents_and_Mobile_Tools.md)**, and **[production evaluation and operations](./12_Production_AI_Evaluation_and_Operations.md)**. Then use **[mobile AI assistant system design](./06_Mobile_AI_Assistant_System_Design.md)**, **[mobile AI testing](./07_Testing_AI_Features_in_Mobile_Apps.md)**, **[multimodal AI](./08_Multimodal_AI_for_Mobile_Apps.md)**, and **[AI UX patterns](./09_AI_UX_Patterns_for_Mobile_Apps.md)** to connect architecture to implementation, user experience, and verification.

---

[⬅️ Back to Engineering](../README.md) · [📚 Back to the Handbook](../../README.md)
