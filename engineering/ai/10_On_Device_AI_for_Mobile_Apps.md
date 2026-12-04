# 📱 On-Device AI for Mobile Apps

> **Choose and ship local inference deliberately: match the task and model to real devices, manage model lifecycle safely, and design for resource limits and unavailable hardware.**

On-device inference means the model executes on the user's device. It can reduce network dependence and keep some inputs local, but it does not automatically guarantee privacy, low latency, or zero cost. Local storage, logs, backups, device resources, and later cloud fallbacks still matter.

This chapter is the AI-curriculum entry point for local inference. For platform API overviews see [On-Device ML for Mobile Engineers](../emerging-tech/01_On_Device_ML.md); for local LLM runtimes, quantization, memory, and thermal considerations see [Local LLMs & SLMs on Mobile Devices](../growth-and-internals/06_Local_LLMs_On_Device.md).

## 1. Decide Whether Local Inference Fits

Start with a user task and requirements, then compare local inference with cloud or hybrid execution:

| Requirement | Local inference may help when… | Validate before choosing |
|---|---|---|
| Data locality | Inputs should be processed without sending them to a service | Logs, analytics, backup, sync, crash reports, and model downloads also respect the policy |
| Offline support | The feature must work without a network | The model and required data are available locally and the result quality is acceptable |
| Latency | Avoiding network round trips materially improves the interaction | Measure end-to-end inference on target devices; local compute can still be slow |
| Cost | Server inference is a meaningful recurring cost | Model distribution, support, storage, energy, and device compatibility have their own cost |
| Model capability | A compact task-specific model can meet the quality bar | Compare with a baseline on realistic task-specific evaluation data |

Use the simplest suitable technology. A platform OCR, speech, or vision API may be preferable to running a general-purpose LLM. A small model is not a good fit merely because it can run locally.

## 2. Establish Device and Model Requirements

Record the requirements for the complete runtime package, not just model weights:

- Supported OS versions, CPU architectures, accelerators, and device classes.
- Peak memory, persistent storage, model download size, startup/load time, and inference latency.
- Supported input formats, locales, context sizes, and output contracts.
- Runtime, tokenizer, operator, and model-version compatibility.
- Quality and safety results for representative device and input slices.

Test on representative lower-memory and older devices as well as current devices. Hardware delegation is not guaranteed to support every operation, and a runtime may fall back to a slower backend. Measure the actual end-to-end result and define the minimum supported capability.

## 3. Package or Download Models Safely

### Bundled models

Bundling gives a predictable offline first run, but increases app size and ties the model update cadence to app releases. Consider app-store size constraints and whether all users need the model.

### Downloadable models

Downloading can reduce initial app size and allow model updates independent of a binary release, but introduces network, storage, availability, and supply-chain requirements:

1. Publish a manifest with model ID, version, runtime compatibility, size, and cryptographic digest.
2. Download over an authenticated or otherwise controlled distribution path.
3. Verify the digest and compatibility before making the model available.
4. Store it in app-private storage and avoid exposing it as executable or user-controlled configuration.
5. Keep the last known-good model until the new version is verified and can be loaded.
6. Handle interrupted downloads, insufficient storage, rollback, and deletion.

Do not treat a remote-config string or successful HTTP response as proof that a model is authentic. Use a reviewed integrity mechanism appropriate to the release pipeline.

## 4. Model Loading and Inference Lifecycle

Keep runtime-specific code behind an application-owned interface:

```kotlin
interface LocalInferenceEngine : AutoCloseable {
    suspend fun load(model: ModelDescriptor): LoadResult
    fun generate(input: InferenceInput): Flow<InferenceEvent>
}

sealed interface InferenceEvent {
    data class TextDelta(val text: String) : InferenceEvent
    data object Completed : InferenceEvent
}
```

This is illustrative application architecture, not a particular vendor SDK. Model initialization can be expensive; load lazily or prewarm only when product measurements justify it. Serialize inference if the runtime is not thread-safe, apply input/output bounds, and close or release native resources when the feature no longer needs them.

Treat cancellation as a lifecycle concern: stop rendering immediately and cancel inference if the runtime supports it. Some native calls may not be interruptible, so avoid starting work that cannot safely finish, especially when the app backgrounds or the device becomes resource-constrained.

Keep inference off the UI thread. For live camera or audio use, apply backpressure and drop stale frames rather than building an unbounded queue. Do not retain media or prompts longer than required for the task.

## 5. Memory, Battery, Thermal, and Model Quality

Quantization can reduce model size and memory use, but it can also change output quality. Measure both. Peak memory includes more than weight files: runtime buffers, activations, tokenizer state, context/KV cache, input media, and the rest of the app all compete for device resources.

Measure:

- Model download and load time.
- Time to first useful output and completion latency.
- Peak resident memory and out-of-memory behavior.
- Energy use and sustained thermal behavior across repeated requests.
- Quality, task completion, and error rates by model version and representative device tier.

Limit context and output size to the feature's need. Pause or stop discretionary heavy work when the app backgrounds, and degrade gracefully if the device is hot, low on memory, or unsupported. Avoid promising that a specific device class always has a given latency without measuring current model/runtime combinations.

## 6. Fallbacks and User Expectations

Define behavior when the model cannot load, a download fails, a device is unsupported, inference times out, or output is invalid:

- Offer a non-AI path or an explicit cloud option only when its data-sharing behavior is clear.
- Do not silently upload local inputs as a fallback.
- Preserve user input and mark partial output as incomplete.
- Explain whether the model is unavailable, still downloading, or unable to handle the request.
- Keep authorization, output validation, and confirmation in trusted application code.

## 7. Release Checklist

- [ ] The user task requires local inference and has a measurable quality bar.
- [ ] Model, runtime, tokenizer, and supported-device versions are recorded.
- [ ] Model origin, license, integrity, and update/rollback path are reviewed.
- [ ] Memory, storage, latency, battery, and thermal behavior are measured on target devices.
- [ ] Inference and media processing do not block the UI or create unbounded work.
- [ ] Cancellation, backgrounding, download failure, and unsupported-device behavior are defined.
- [ ] Local and cloud processing behavior is disclosed; fallback does not silently change it.
- [ ] Logs, backups, analytics, and deletion behavior match the privacy requirements.
- [ ] Model changes pass the [production AI evaluation workflow](./12_Production_AI_Evaluation_and_Operations.md).

## Interview Follow-Ups

**Does on-device AI guarantee privacy?**  
No. Inputs may still be exposed through logs, backups, analytics, synchronization, or a cloud fallback. Review the complete data lifecycle.

**How do you choose between a bundled and downloaded model?**  
Compare first-run offline needs and app-size constraints with download availability, storage, integrity, compatibility, and rollback requirements.

**Why might a quantized model still cause memory issues?**  
Weights are only part of peak memory. Runtime buffers, activations, context/KV cache, input data, and the rest of the app also consume memory.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
