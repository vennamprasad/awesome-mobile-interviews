# 🤖 AI Engineering for Mobile Developers

> **A practical path to building reliable AI features in Android, iOS, and cross-platform apps—from model and API fundamentals to retrieval, on-device inference, evaluation, and safe product operations.**

AI topics already live in several parts of this handbook. This hub connects that material into a guided curriculum and links to the existing platform-specific deep dives rather than duplicating them.

## Learning Map

![AI engineering learning map](./AI_Learning_Path.svg)

Diagram source: [`AI_Learning_Path.mmd`](./AI_Learning_Path.mmd).

## Curriculum

| Stage | Chapters | What you will learn |
|---|---|---|
| **1. Foundations and contracts** | [01 · AI foundations](./01_AI_Foundations_for_Mobile_Engineers.md) → [02 · Cloud integration](./02_Cloud_AI_Integration_for_Mobile_Apps.md) → [03 · Prompt design](./03_Prompt_Design_and_Structured_Output.md) → [04 · Production RAG](./04_Production_RAG_for_Mobile_Products.md) | Model concepts, app/backend boundaries, structured outputs, and permission-aware retrieval. |
| **2. Runtime and input choices** | [10 · On-device AI](./10_On_Device_AI_for_Mobile_Apps.md) · [08 · Multimodal AI](./08_Multimodal_AI_for_Mobile_Apps.md) | Local, cloud, and hybrid inference; image, audio, and live media workflows. |
| **3. Product behavior and safeguards** | [09 · AI UX](./09_AI_UX_Patterns_for_Mobile_Apps.md) · [05 · Security and privacy](./05_AI_Security_Privacy_and_Responsible_Design.md) · [11 · Agents and tools](./11_AI_Agents_and_Mobile_Tools.md) | User control, trust boundaries, consent, and bounded tool execution. |
| **4. Verification and operations** | [07 · Testing AI features](./07_Testing_AI_Features_in_Mobile_Apps.md) → [12 · Evaluation and operations](./12_Production_AI_Evaluation_and_Operations.md) | Deterministic client tests, AI quality evaluation, telemetry, rollout, and rollback. |
| **5. System-design practice** | [06 · Mobile AI assistant](./06_Mobile_AI_Assistant_System_Design.md) | Apply the concepts in an end-to-end mobile system-design exercise. |

### Suggested route

1. Learn the foundations, then work through cloud integration, prompt contracts, and RAG.
2. Compare on-device and multimodal approaches for the product's task and constraints.
3. Design the user experience and security boundaries before adding agent tools.
4. Test deterministic app behavior, then evaluate and operate model quality in production.
5. Finish with the mobile AI assistant system-design exercise.

### Choose a focused route

- **Cloud feature:** [02 · Cloud integration](./02_Cloud_AI_Integration_for_Mobile_Apps.md) → [03 · Prompt design](./03_Prompt_Design_and_Structured_Output.md) → [07 · Testing](./07_Testing_AI_Features_in_Mobile_Apps.md)
- **Knowledge assistant:** [04 · Production RAG](./04_Production_RAG_for_Mobile_Products.md) → [05 · Security and privacy](./05_AI_Security_Privacy_and_Responsible_Design.md) → [12 · Evaluation and operations](./12_Production_AI_Evaluation_and_Operations.md)
- **On-device or media feature:** [10 · On-device AI](./10_On_Device_AI_for_Mobile_Apps.md) → [08 · Multimodal AI](./08_Multimodal_AI_for_Mobile_Apps.md) → [09 · AI UX](./09_AI_UX_Patterns_for_Mobile_Apps.md)
- **Tool-using assistant:** [11 · Agents and tools](./11_AI_Agents_and_Mobile_Tools.md) → [05 · Security and privacy](./05_AI_Security_Privacy_and_Responsible_Design.md) → [06 · System design](./06_Mobile_AI_Assistant_System_Design.md)

## Related Deep-Dive Guides

- **[AI Engineering & Skills for the AI Era](../emerging-tech/04_AI_Engineering_Skills.md):** introductory RAG, agents, embeddings, prompt examples, and local models.
- **On-device AI:** [On-Device ML for Mobile Engineers](../emerging-tech/01_On_Device_ML.md) covers Core ML, TensorFlow Lite, MediaPipe, hardware acceleration, and quantization; [Local LLMs & SLMs on Mobile Devices](../growth-and-internals/06_Local_LLMs_On_Device.md) covers runtime and resource details.
- **Agents:** [Agentic Mobile Systems](../growth-and-internals/08_Agentic_Mobile_Systems_and_On_Device_Tool_Use.md) provides Android/iOS tool-use examples and mobile action patterns.
- **Evaluation:** [Production AI Evaluation & Observability](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md) provides a complementary metric catalog and quality checklist.
- **[Python AI and Edge ML](../python/04-ai-and-edge-ml/README.md):** model conversion and adjacent Python engineering material.

## Content Principles

- Teach AI as part of a complete mobile product flow, including client, backend, and model boundaries.
- Separate deterministic application responsibilities—validation, authorization, privacy, and tool execution—from probabilistic model behavior.
- Explain trade-offs with measurable criteria such as quality, latency, cost, battery, memory, and network availability.
- Use minimal, versioned examples and distinguish illustrative pseudocode from runnable production code.
- Prefer privacy-preserving telemetry and clearly document when user data leaves the device.
- Link to existing platform, security, testing, and backend chapters rather than repeating their full contents.

---

[⬅️ Back to Engineering](../README.md) · [📚 Back to the Handbook](../../README.md)
