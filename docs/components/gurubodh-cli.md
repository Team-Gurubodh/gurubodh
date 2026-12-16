# Gurubodh CLI: How It Works

<doc_index>
How the content CLI's proofreading path works internally: `prep-subject`,
`lab proofread`, the proofreading service, and the checkpoint that makes
`prep-subject` resumable. Other parts of the CLI are not described yet.
</doc_index>

## Purpose and boundaries

The CLI turns a subject DOCX into canonical chapter text. Proofreading is the
step that sends each chapter to Google's Gemini API and validates the answer;
its output becomes canonical text. This guide covers that path only. For the
component's place in the system, see the [architecture overview](../architecture.md).
For setup, commands and recovery steps, use the CLI's own README and
operations guides, not this page.

## Layers and main abstractions

| Layer | Abstraction | Responsibility |
| --- | --- | --- |
| Orchestration | [`run_resumable_prep_job`](../../tools/gurubodh-cli/gurubodh/prep_subject_checkpoints.py) | Runs `prep-subject`: prepares chapters, loops over them, decides which failures stop the whole run, writes the audit, publishes only after every chapter succeeds. |
| Orchestration | [`run_lab_proofread`](../../tools/gurubodh-cli/gurubodh/lab_proofread.py) | Runs `lab proofread`: one non-canonical request, with its own report. |
| State | [`PrepCheckpointManager`](../../tools/gurubodh-cli/gurubodh/prep_checkpoint.py) | Owns the job checkpoint: per-chapter state, job status, reuse of successful chapters on `--resume`, publication. |
| Chapter work | [`write_canonical_chapter_artifacts`](../../tools/gurubodh-cli/gurubodh/proofreading/artifacts.py) | Proofreads one chapter and writes its canonical artifacts. |
| Provider-neutral policy | [`ProofreadingService`](../../tools/gurubodh-cli/gurubodh/proofreading/service.py) | Wraps one transport with input limits, request pacing, retries, the answering-model check and response validation. |
| Policy helpers | [`RequestPolicy`, `RequestRateLimiter`](../../tools/gurubodh-cli/gurubodh/proofreading/policy.py) | Classify SDK errors, decide retries and pace requests. |
| Validation | [`parse_structured_response`](../../tools/gurubodh-cli/gurubodh/proofreading/validation.py) | Turns the raw answer into a validated correction. |
| Transport | [`GeminiTransport`](../../tools/gurubodh-cli/gurubodh/proofreading/gemini.py) | Makes one Gemini SDK call and reports the text, usage and the model that answered. |
| Composition | [`GeminiProofreader`](../../tools/gurubodh-cli/gurubodh/proofreading/gemini.py) | Builds a `ProofreadingService` over a `GeminiTransport`. |

## Main sequence: one chapter

```mermaid
sequenceDiagram
  participant L as prep-subject loop
  participant S as ProofreadingService
  participant T as GeminiTransport
  participant G as Gemini API
  L->>S: proofread(chapter text)
  S->>T: send(text)
  T->>G: generate_content(model, text)
  G-->>T: answer text, usage, model_version
  T-->>S: raw response (text, usage, answering model)
  S->>S: answering model equals requested model?
  S->>S: validate the answer
  S-->>L: validated correction, or ProofreadingError
  L->>L: record chapter success or failure in the checkpoint
```

`lab proofread` makes the same call from `run_lab_proofread` and keeps the
result in its own report instead of a checkpoint.

## Failure handling and state

| Failure | Handled by | Result |
| --- | --- | --- |
| SDK, network or HTTP errors | `ProofreadingService` with `RequestPolicy` | Retried when transient; otherwise raised as a `ProofreadingError`. |
| Invalid answer, oversized input | `ProofreadingService` | Raised as a `ProofreadingError` for that chapter. |
| Answer from a different model, or none named | `ProofreadingService` | Raised as `model_mismatch`. It is a `ProofreadingError`, so it is never retried. |
| `missing_credentials`, `missing_dependency`, `model_mismatch` | the `prep-subject` loop | Whole-run stop: the chapter is marked failed, later chapters stay pending, nothing is published, an audit report is written. |
| Other chapter failures | the `prep-subject` loop | The chapter is marked failed and the loop continues. Two consecutive infrastructure failures open a circuit breaker; the run ends incomplete. |

State that persists: the job checkpoint under the subject directory records each
chapter as pending, failed or succeeded, plus job status and publication state.
`--resume` reuses succeeded chapters. Publication happens only after every
chapter succeeded. Each run writes an audit report whose failure message is cut
at 500 characters, so an error that must carry recovery steps has to fit within that limit.

## Last updated by

Issue #399, slice S1 (answering-model check).
