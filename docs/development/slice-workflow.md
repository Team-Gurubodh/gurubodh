# Slice Development Workflow

<record_type>workflow_guide</record_type>
<status>active</status>

The required process for all GitHub issue work, delegated here by [AGENTS.md](../../AGENTS.md). The [phase files](workflow/) are part of this workflow. Skills explain how to carry it out; they add no policy or gates.

## Purpose

1. **Controlled delivery.** Work stays within accepted scope, decisions carry explicit maintainer approval, and results are verified with recorded evidence.
2. **Maintainer understanding.** Through each issue, the maintainer builds a working understanding of Gurubodh's components, abstractions, layers, and their interactions.

Both matter: approving something without understanding it passes a gate but misses the second goal. So when presenting requirements, designs, and results, explain the relevant parts of the system, not only the change, at a depth suited to the maintainer's familiarity. This shapes how work is discussed; it adds no gate.

## How Work Moves

An **issue** defines the whole scope. It is split into **slices**: bounded outcomes with explicit exclusions, mapped requirements, and acceptance criteria. Each slice moves through **phases**. Work happens in **sessions**, which start by restoring context and end with a handoff. A slice may take several sessions and a session may cover several slices. A handoff ends a session, even mid-phase; a phase change or short exchange does not. Ending a session completes no phase, slice, or issue.

## Reading Route

Read this file, then [slice-session](../../.agents/skills/slice-session/SKILL.md). Before an activity, read what its row names. Open `SKILL.md` files directly if you have no skill discovery. Read relevant technical and historical documentation as needed, but never instead of the code: where they disagree, the code shows what is implemented.

| Activity | Phase file | Skill and references |
| --- | --- | --- |
| Start, resume, or pause | None | slice-session |
| Requirements and coverage | [planning.md](workflow/planning.md) | slice-session, [interview protocol](interview-protocol.md) |
| Design, or material design change | [design-review.md](workflow/design-review.md) | [slice-design-review](../../.agents/skills/slice-design-review/SKILL.md) |
| Tests, implementation, verification | [verification.md](workflow/verification.md) | Component guide and tests |
| Issues, branches, commits, Projects, PRs | None | [github-workflow](../../.agents/skills/github-workflow/SKILL.md), [GitHub conventions](github-workflow.md) |
| Publish, merge, or close | [publish-and-close.md](workflow/publish-and-close.md) | github-workflow |

Use the [record formats](templates/slice-records.md). They are aids, not extra gates.

### Gates

- **Design before code.** No implementation until the specification and the active slice's plan and design are accepted, published, and verified. A material change returns to design review.
- **No merge without instruction.** Merging, squashing, rebasing, or otherwise integrating into the target branch needs explicit maintainer instruction.
- **No closure without confirmation.** Close an issue only after the maintainer confirms "implementation verified" and instructs closure.

## Applicability

This applies to every GitHub issue, whatever its size or type, from September 18, 2026. Scale phase outcomes to the task, but never drop design review and acceptance. See [Exceptions](#exceptions).

## Requirements and Approval

Before proposing new or changed scope, restore the issue discussion, accepted decisions, relevant docs, and code facts. Discovery covers the problem, user journey, success criteria, boundaries, inputs and outputs, failure behavior, constraints, and acceptance examples. Reuse known answers, ask about real gaps, and explain what does not apply.

The **specification** states what to deliver: stable requirement IDs, constraints, exclusions, acceptance criteria, examples, and classified questions. The **plan and design** state how the active slice delivers its requirements. The order is:

1. Accept and publish the specification.
2. Accept and publish the active slice's plan and design, usually in one confirmation naming both versions.
3. Prepare tests and implement.

**What counts as approval.** Only the maintainer's explicit approval, for the version and scope named. Silence, elapsed time, and publishing a draft do not. Approving a specification or a roadmap does not approve any design. On resumption, reuse recorded approvals and continue from the missing step.

**Changes.** A revision lists what changed, why, which record it replaces, and what approval it needs. Calling a material change a "clarification" does not avoid this. If design raises a product question, pause the affected work, get the revised requirement approved, and keep unrelated decisions.

**Read-back.** After publishing an acceptance record or editing an issue body, read it back and compare it with your text, including content that should be preserved. For other comments, a returned URL is enough. If a write or read-back fails, the record is unsaved or unverified: save the text and its status locally, restore the remote content, and retry within your authorization. A decision accepted but not yet saved is not recorded acceptance.

### Handling Unanswered Questions

Separate facts, maintainer decisions, your recommendations, and assumptions. For each open question, name the affected work and classify it:

- **Blocking:** it can change behavior, contracts, or verification. Stop dependent work until it is resolved and approved.
- **Nonblocking:** it cannot. Say why current work is independent and when the answer is needed. Reclassify if that changes.

A proposed default for an optional preference is not a decision. Discovery ends when the result can be stated, verified, and approved, and every remaining question has a classification, scope, and resolution point.

## Phase Outcomes

| Phase | Outcome needed to advance |
| --- | --- |
| Planning | Accepted specification; slice outcome, exclusions, requirements, acceptance criteria, uncertainties, and verification approach |
| Interface design | Plan and design accepted, published, and verified |
| Test preparation | Success and failure cases, independent expectations, fixtures, and commands; executable tests where appropriate |
| Implementation | Changes meet the contract, checks pass, and the walkthrough is given or waived |
| Integration verification | Evidence from real boundaries, reconciliation with parent requirements, slice-completion record |

### Advancing Through Phases

Advance only when the current outcome is met, and respect dependencies recorded in related issues. Ask the maintainer about product choices, scope changes, and reserved decisions. Routine technical choices within an accepted design need no permission. Interface design is always required; another phase may be marked not applicable with a recorded reason, which does not remove required testing. New findings can reopen a phase.

For refactoring, define the behavior that must not change. Use mocks or fakes to isolate and to test failures, but test real validators, storage, and integration boundaries early: mocks alone do not prove integration. Scale checks to the change and follow the issue's verification requirements.

## Authoritative Records

GitHub issues hold all scope, decisions, progress, evidence, and handoffs. Project board status only reflects them.

- The parent issue holds one current [coverage checklist](workflow/planning.md#requirement-coverage). A slice with a sub-issue records its details and handoffs there; the parent links to them.
- Record each design, decision, and verification result once, in its owning issue. Link to it afterwards.
- Post **one comment per milestone**: accepted design, completed slice, delivery. A session ending there uses that comment as its handoff.
- State what is new and the current status. Do not restate what is unchanged. The latest handoff or completion record is current; it need not list what it supersedes.
- Next to a link, give its subject, version, and status. A link alone proves nothing.
- Keep proposals distinct from accepted decisions. A consolidated record may replace an older one if it says so and keeps the acceptance history.
- Once implemented, move lasting technical decisions into interface, schema, or decision documentation.

## Session Entry and Exit

**Start:** read the issue and discussion, accepted decisions, and latest handoff. Name the slice, phase, and session goal. Do not reopen decisions without new evidence.

**End:** record a handoff in the slice's issue. If the session's last action posted a record, add a **Session ends** line and the handoff fields to it; otherwise post a short comment. A handoff states:

- the slice and phase;
- where the work is (branch, commit, PR; local, committed, or published);
- blockers and pending maintainer decisions;
- the exact next step.

Add anything else only if it changed this session and is not recorded elsewhere. Keep accepted decisions separate from drafts and unverified changes. For several slices, give each its state in its own issue.

## Exceptions

The maintainer may grant limited exceptions, but **design review and explicit acceptance cannot be skipped**. Individual design review items become optional only when you ask and the maintainer approves; a general request to simplify is not enough.

Record each exception and what still applies in the issue. No justification is required. An exception covers only its stated work, never permits unverified claims of completion, and does not waive issue-first, branch, testing, or merge rules unless it says so.

## Workflow Review

Record proposed process improvements in an issue. The current workflow applies until the maintainer approves a change.
