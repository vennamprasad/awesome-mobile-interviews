# 🔎 Production RAG for Mobile Products

> **Design retrieval-augmented generation (RAG) as a permission-aware search and answer pipeline—not as a vector database attached to a prompt.**

## 1. What RAG Does

Retrieval-augmented generation finds relevant, current information and supplies it to a model for a response. It can reduce dependence on information stored in model parameters, but it does not guarantee that the model will use retrieved evidence correctly or answer accurately.

A typical request flow:

```plantuml
@startuml
!theme plain
skinparam DefaultFontColor #1f2937
skinparam ArrowColor #5b6b8c
skinparam ArrowFontColor #1f2937
skinparam ActivityBackgroundColor #eef2fb
skinparam ActivityBorderColor #5b6b8c
skinparam ActivityDiamondBackgroundColor #dfe5fb
title Permission-Aware RAG Request Path

start
:Authenticate requester;
:Resolve permitted data scope;
if (Authorized?) then (yes)
  :Retrieve only within permitted scope;
  :Filter, rank, and select evidence;
  if (Useful evidence found?) then (yes)
    :Generate from bounded evidence;
    :Validate cited IDs against retrieved set;
    :Return answer with trusted source metadata;
  else (no)
    :Return an insufficient-evidence outcome;
  endif
else (no)
  :Deny or narrow the request safely;
endif
stop

note right
  Authorization must be enforced
  before private content reaches
  the model.
end note
@enduml
```

In most mobile products, data ingestion, indexing, authorization, retrieval, and model calls belong on a trusted backend. A local RAG design can be appropriate for personal data that should remain on-device, but it still needs local access controls, secure storage, deletion handling, and realistic device performance testing.

## 2. Prepare and Index the Corpus

Treat ingestion as a repeatable data pipeline:

1. **Identify trusted sources.** Record ownership, permitted use, access scope, source timestamps, and deletion requirements.
2. **Normalize content.** Extract text and relevant structure from source formats while preserving titles, section paths, stable source IDs, and timestamps.
3. **Remove or isolate unusable content.** Handle duplicates, boilerplate, unsupported files, empty documents, and malformed encodings explicitly.
4. **Split into chunks.** Prefer meaningful boundaries such as sections or paragraphs. Keep enough neighboring context for each chunk to be understandable.
5. **Attach metadata.** Include stable document and chunk IDs, tenant or owner scope, source version, language, and update/deletion state as needed.
6. **Embed and index.** Use an embedding model compatible with query embedding and the selected index. Record model/version information so incompatible vectors are not mixed silently.
7. **Publish atomically.** Build or update an index version and switch traffic only after it is complete and verified.

Chunk size and overlap are not universal constants. Large chunks may contain irrelevant material and consume more context; very small chunks can lose meaning. Tune chunking on representative queries using retrieval measurements and human review.

When the embedding model or preprocessing changes, plan for re-embedding and index migration. Keep a rollback path until the new index has been checked.

## 3. Retrieve Before You Generate

At query time, the backend should authenticate the requester and establish the allowed data scope before any private candidate content is passed to the model. Apply tenant, owner, document, and other access filters as part of retrieval—not as instructions in the prompt.

A common retrieval pipeline is:

1. **Query preparation:** Normalize the query only when appropriate; preserve the user's meaning and locale.
2. **Candidate retrieval:** Use semantic search, keyword search, or hybrid search. Semantic search can find related wording; keyword search can be stronger for exact names, IDs, and terms.
3. **Authorization filtering:** Enforce access constraints in the trusted data layer. Verify that cached results cannot cross users, tenants, or permission changes.
4. **Reranking:** Optionally rerank a bounded candidate set using a model or ranking function when relevance justifies the added latency and cost.
5. **Context selection:** Deduplicate, cap the number and size of passages, and include only evidence relevant to the request.
6. **Evidence threshold:** If no candidate meets a useful relevance threshold, return an explicit “not enough information” path rather than generating an unsupported answer.

The appropriate retrieval strategy depends on the corpus. Benchmark hybrid, semantic, and keyword approaches against actual questions instead of selecting a vector database based only on popularity.

## 4. Build a Grounded Answer Contract

Pass evidence with stable reference IDs and source metadata, not just anonymous text. Ask the model to answer only from the provided evidence and return references to the evidence it used. This instruction is useful but not an enforcement mechanism.

Illustrative internal context:

```json
{
  "question": "When does the return window end?",
  "evidence": [
    {
      "source_id": "policy-42",
      "chunk_id": "policy-42-section-3",
      "text": "Eligible unused plans may be returned within 30 days of purchase."
    }
  ]
}
```

Before displaying citations, resolve each returned ID against the exact retrieved set and the user's current permissions. Do not let the model invent a URL or choose an arbitrary document ID as a citation. Render trusted source titles and links from backend metadata.

Define distinct outcomes for:

- **Grounded answer:** Evidence supports the response and valid citations are available.
- **Insufficient evidence:** No suitable passage was retrieved; ask a clarifying question or abstain.
- **Retrieval failure:** Search or index service is unavailable; report a recoverable failure rather than implying no information exists.
- **Generation failure:** Model output is invalid, incomplete, refused, or unsupported; do not present it as a verified answer.

The [structured output guide](./03_Prompt_Design_and_Structured_Output.md) covers parsing and validating model response contracts.

## 5. Freshness, Updates, and Deletion

An index can become stale when source content changes or access is revoked. Define how updates, deletes, and permission changes propagate through source storage, chunk records, embeddings, caches, and replicas.

- Use stable IDs and version metadata to associate indexed chunks with source records.
- Remove or invalidate deleted content and derived vectors according to the product's retention policy.
- Invalidate retrieval caches when permissions or source versions change.
- Monitor indexing lag and failed ingestion jobs.
- Do not claim immediate deletion if asynchronous index cleanup can leave content searchable for a period; define and communicate the actual behavior.

For private or regulated data, document where original text, chunks, embeddings, prompts, and generated responses are stored and who can access them. Embeddings can encode information about the source and should not be assumed harmless or anonymous.

## 6. Evaluate Retrieval and Answers Separately

Create a reviewed evaluation set with realistic questions, expected relevant sources, access scopes, and cases that should produce no answer. Include exact-match queries, paraphrases, ambiguous questions, stale or conflicting documents, multilingual content, and users with different permissions.

### Retrieval metrics

- **Recall@k:** Does the top-k retrieved set include relevant evidence?
- **MRR:** How highly ranked is the first relevant result?
- **nDCG:** Are multiple relevant results ordered usefully?
- **Unauthorized retrieval count:** Did any result outside the requester's allowed scope enter the candidate set? The target is zero.

### Answer metrics

- Factual correctness and support from retrieved evidence.
- Citation validity and whether citations support the associated claims.
- Appropriate abstention when evidence is missing or conflicting.
- User task success, correction rate, and time to useful answer.

Good retrieval scores do not guarantee grounded generation. Evaluate retrieval and answer quality independently and end-to-end. Use the existing [AI evaluation and observability guide](../emerging-tech/06_Production_AI_Evaluation_and_Observability.md) for test layering, rollout, and monitoring.

## 7. Mobile Product Considerations

For mobile clients, keep retrieval and model orchestration behind a stable app-owned API unless a deliberate on-device architecture is needed. The client should:

- Send only the query and context the user expects to share.
- Support cancellation, timeouts, streaming or job status as appropriate.
- Display source references and make uncertainty or insufficient evidence clear.
- Preserve the query and allow correction or retry after transient errors.
- Avoid caching sensitive answers beyond the product's retention requirements.

If documents are indexed locally, account for storage limits, model download size, device memory, offline updates, battery, deletion, and data migration. See [On-Device ML](../emerging-tech/01_On_Device_ML.md) and [cloud AI integration](./02_Cloud_AI_Integration_for_Mobile_Apps.md).

## 8. Common Failure Modes

| Failure | Why it happens | Better approach |
|---|---|---|
| Plausible answer with no evidence | Generation is treated as retrieval or factual verification | Require evidence, validate citations, and abstain when retrieval is weak |
| Relevant result leaks across accounts | Filtering is performed in the prompt or after model context assembly | Enforce authorization in the trusted retrieval layer and test isolation |
| Search misses exact product names | Semantic similarity is used as the only retrieval method | Evaluate keyword and hybrid retrieval against exact-match cases |
| Answers cite invented sources | The model is allowed to create source links or IDs | Resolve citation IDs against the retrieved set and render trusted metadata |
| Deleted content remains searchable | Indexes, caches, and vectors are not included in deletion workflows | Track derived records and define invalidation and deletion guarantees |
| A new embedding model silently degrades results | Query and corpus vectors use incompatible configurations | Version embeddings and migrate/rebuild indexes deliberately |
| More context makes answers worse | Irrelevant or redundant chunks consume the context budget | Deduplicate, rerank, cap, and measure context selection |

## Interview Follow-Ups

**Why can RAG still hallucinate?**  
Retrieval may return irrelevant or incomplete evidence, and generation can misinterpret or ignore it. Measure retrieval and answer quality separately, validate citations, and design a safe abstention path.

**Where should authorization happen?**  
In trusted backend or local data access code before private content is passed to the model. Prompt instructions are not an access-control boundary.

**How do you handle a document deletion?**  
Propagate it to the source mapping, chunks, vectors, caches, and replicas under a defined retention/deletion policy, then verify the content is no longer retrievable for affected users.

---

[⬅️ Back to AI Engineering](./README.md) · [📚 Back to the Handbook](../../README.md)
