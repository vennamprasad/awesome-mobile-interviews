# ✨ AI UX Patterns for Mobile Apps

> **Design AI interactions that are understandable, interruptible, correctable, and useful—even when the model is uncertain, slow, or wrong.**

AI UX is not a chat window placed around a model. The interface should help people understand what the system can do, what it is doing, what it used, and how to correct or stop it.

## 1. Start with the User's Task

Use AI only where flexible interpretation or generation improves a specific user task. Prefer a direct, deterministic control when it is faster and clearer.

For each feature, define:

- The user goal and the expected value of AI.
- What input the user chooses or provides.
- What the system will do with that input.
- What counts as a useful result and what counts as an acceptable failure.
- Which actions remain under the user's control.

Avoid adding an open-ended assistant when a focused action—such as “summarize this document” or “rewrite this draft”—would serve the use case more clearly.

## 2. Set Expectations and Show System State

Use plain language to explain the feature's capability and limits. Avoid implying that generated output is verified or authoritative.

Represent important states explicitly:

| State | UX goal |
|---|---|
| Ready | Make the available task and expected input clear |
| Preparing | Show that the request has started and can be cancelled |
| Streaming | Indicate that output is partial and still being generated |
| Complete | Mark completion and provide sources or next actions where relevant |
| Insufficient evidence | Explain that the system could not find enough support |
| Needs review | Invite the user to verify or edit before using the result |
| Failed or offline | Explain the recoverable problem and preserve the user's input |
| Cancelled | Stop updates and do not imply the request completed |

Use meaningful progress signals rather than fake percentage bars when completion time is unknown. For streamed text, make it visually clear that the answer is still in progress. Do not speak or announce every token to screen readers; announce meaningful status changes and the completed result.

## 3. Make Results Easy to Verify and Correct

Users need practical control over model output:

- Preserve the original user input and make edits reversible.
- Provide edit, retry, copy, dismiss, or undo affordances appropriate to the task.
- Show citations close to the claims they support and let users inspect the source.
- Distinguish model-generated content from user-authored or retrieved content.
- Explain uncertainty in context; avoid decorative confidence percentages unless calibrated and validated for the specific use case.
- Provide a correction or feedback path when output quality matters.

For RAG, render source metadata from trusted records rather than trusting model-generated URLs or titles. See [Production RAG](./04_Production_RAG_for_Mobile_Products.md).

## 4. Keep Actions User-Controlled

Separate a model's proposal from application execution:

```text
User asks for an action
  -> model proposes a typed action
  -> application validates arguments and authorization
  -> UI shows the exact effect
  -> user confirms or edits
  -> trusted code executes and reports the result
```

Confirmation should include the relevant recipient, content, amount, date, or other consequential parameters. Do not treat generated text as consent. For low-risk, reversible changes, an undo action may be appropriate; for external, destructive, or financial actions, require explicit confirmation and enforce authorization in trusted code.

See [AI Security & Privacy](./05_AI_Security_Privacy_and_Responsible_Design.md) and [Agentic Mobile Systems](../growth-and-internals/08_Agentic_Mobile_Systems_and_On_Device_Tool_Use.md) for action boundaries.

## 5. Design for Latency and Interruption

Mobile users may switch apps, lose connectivity, receive a call, or change their mind. Design the interaction around real request states:

- Keep the UI responsive and retain the user's draft.
- Allow cancellation when work is no longer wanted.
- Do not silently retry a partially displayed generation.
- Clearly distinguish interruption from completion.
- Make retry a deliberate action when the new result may differ or incur cost.
- Use a durable job pattern only when work must outlive the current screen or connection.
- Explain when a feature requires network access and provide a useful alternative where possible.

For API and lifecycle handling, see [Cloud AI Integration](./02_Cloud_AI_Integration_for_Mobile_Apps.md); for deterministic UI and lifecycle tests, see [Testing AI Features](./07_Testing_AI_Features_in_Mobile_Apps.md).

## 6. Accessibility and Inclusion

Generated content can be long, dynamic, and variable in structure. Verify that:

- Dynamic updates do not repeatedly steal screen-reader focus.
- Status changes and completion are announced accessibly.
- Sources, errors, and confirmation controls have meaningful accessible labels.
- Layouts support large text, display scaling, landscape, resizing, and keyboard navigation.
- Color is not the only signal for generated, uncertain, or failed content.
- Voice input and output are optional when possible, and transcripts can be reviewed or corrected.
- Supported languages, dialects, and input conditions are tested with representative users and data.

AI outputs can reflect gaps in training or evaluation data. Do not assume one successful language or accessibility test generalizes to all users.

## 7. Privacy and User Trust

Before capture or submission, make relevant processing clear: what is sent, whether it leaves the device, and whether it is retained. Ask for camera, microphone, or other sensitive access at the point it is needed and distinguish operating-system permission from consent to AI processing.

Avoid exposing prompt contents in notifications, analytics, crash reports, or shared screens by default. Give users meaningful control over conversation history, uploaded media, and deletion where the product stores them. See [Multimodal AI](./08_Multimodal_AI_for_Mobile_Apps.md) for media capture and [AI Security & Privacy](./05_AI_Security_Privacy_and_Responsible_Design.md) for the complete data lifecycle.

## 8. Validate UX with Evidence

Test more than whether the model returns text:

- Can users tell when output is partial, complete, uncertain, or failed?
- Can users find and verify cited sources?
- Can they stop a request and retain their draft?
- Do they understand which actions will occur before confirming?
- Can they recover from a wrong result without losing work?
- Do screen readers, large text, reduced motion, and keyboard input remain usable?
- Do users understand whether content is processed locally or sent to a service?

Combine usability studies with task completion, correction, abandonment, and support signals. Do not optimize solely for engagement or number of generated responses; the product should help users complete their task safely and efficiently.

## UX Review Checklist

- [ ] AI is used for a defined user task and is preferable to a simpler deterministic interaction.
- [ ] Capability, processing mode, and important limitations are clear.
- [ ] Loading, streaming, completion, abstention, cancellation, and failure are distinct.
- [ ] Users can edit or correct output and preserve their original input.
- [ ] Sources are inspectable and represented using trusted metadata.
- [ ] Consequential actions show exact parameters and require meaningful confirmation.
- [ ] Dynamic output and controls work with accessibility services and large text.
- [ ] Capture, upload, retention, and deletion expectations are understandable.
- [ ] UX is validated with realistic users and measurable task outcomes.

## Interview Follow-Ups

**How should an app communicate confidence in a generated answer?**  
Use evidence and plain-language uncertainty where useful. Avoid uncalibrated numeric confidence, and distinguish “no evidence found” from “the service failed.”

**Should every generated answer require confirmation?**  
Not necessarily. Match friction to impact: passive text may be reviewed or edited, while external or irreversible actions should show exact details and require explicit consent.

**How do you prevent a streaming UI from being misleading?**  
Mark output as in progress, distinguish partial from completed responses, provide cancellation, and never present a truncated stream as a finished answer.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
