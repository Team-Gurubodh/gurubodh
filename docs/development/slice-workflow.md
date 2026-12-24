# Slice Development Workflow

<record_type>workflow_guide</record_type>
<status>active</status>

This document defines the required process for GitHub issues. The [AGENTS.md](../../AGENTS.md)  file delegates this responsibility here. Supporting skills explain how to carry out activities for the slice workflow. Supporting skills do not introduce policy or approval gates.

## Purpose

This workflow serves two goals:

1. **Controlled delivery.** Work stays within accepted scope, decisions carry
   explicit maintainer approval, and results are verified with recorded evidence.
2. **Maintainer understanding.** Through each issue, the maintainer builds and
   keeps a working understanding of Gurubodh's components, abstractions, and
   layers, and of how they interact.

Treat both as outcomes of the collaboration. An approval given without
understanding what was approved satisfies the gate but misses the second goal.
When presenting requirements, designs, and results, explain the relevant parts
of the system, not only the change, at a depth suited to the maintainer's
familiarity with the area. This goal guides how work is presented and discussed;
it adds no approval gate beyond those defined below.

## Reading Route

Read this workflow, then read slice-session [skill](../../.agents/skills/slice-session/SKILL.md). Restore the issue context and select resources for the active phase. Before you start an activity, read the phase file named for it below, if any. Phase files are part of this workflow and have the same authority. If you do not know how to discover skills automatically, open the linked SKILL.md files directly. Read relevant technical and historical documentation as needed, but never instead of the code: where they disagree, the code shows what is implemented.

| Activity | Read first | Skill and references |
| --- | --- | --- |
| Start, resume, or pause | None | [slice-session](../../.agents/skills/slice-session/SKILL.md); complete issue/discussion, accepted decisions, latest handoff; [session requirements](#session-entry-and-exit) |
| Discover requirements and plan coverage | [`planning.md`](workflow/planning.md) | slice-session; [requirements and approval](#requirements-and-approval), [interview protocol](interview-protocol.md), [coverage](workflow/planning.md#requirement-coverage), applicable goals/contracts |
| Review initial or materially changed design | [`design-review.md`](workflow/design-review.md) | [slice-design-review](../../.agents/skills/slice-design-review/SKILL.md); [design contract](workflow/design-review.md#interface-design-review), existing implementation and applicable technical references |
| Prepare tests and implement | [`verification.md`](workflow/verification.md) | [phase outcomes](#phase-outcomes), accepted design and questions; component README and relevant contracts/tests |
| Verify and reconcile | [`verification.md`](workflow/verification.md) | [verification](workflow/verification.md#verification-and-delivery-status), [reconciliation](workflow/verification.md#slice-reconciliation); component verification commands and real integration boundaries |
| Operate on issues, branches, commits, Projects, or PRs | None | [github-workflow](../../.agents/skills/github-workflow/SKILL.md), [GitHub conventions](github-workflow.md); optional [command tutorial](git-github-cli-workflow-tutorial.md) |
| Publish, integrate, or close | [`publish-and-close.md`](workflow/publish-and-close.md) | github-workflow; [publication and integration](workflow/publish-and-close.md#publication-and-integration), [whole-issue completion](workflow/publish-and-close.md#whole-issue-completion) |

Use the required [record formats](templates/slice-records.md) for specifications, coverage, plan/design acceptance, slice completion, and handoffs. This workflow and its phase files outline this content. Formats are simple aids, not extra gates.

### Gates

These gates always apply. Their full rules are in the linked sections.

- No implementation before the active slice's plan and design are accepted, published and verified. Material design changes return to design review. ([Interface Design Review](workflow/design-review.md#interface-design-review))
- No merge, squash, rebase or integration into the target branch without explicit maintainer instruction. ([Publication and Integration](workflow/publish-and-close.md#publication-and-integration))
- No issue closure until the maintainer confirms "implementation verified" and instructs closure. ([Whole-Issue Completion](workflow/publish-and-close.md#whole-issue-completion))

## Core Terms and Their Relationship

A GitHub issue defines the overall scope. Break that scope into slices, advance each slice through phases, and use sessions to do the work.


| Term | Definition | When it is complete or ends |
| --- | --- | --- |
| Slice | A bounded unit of an issue's scope. It has a clear outcome, explicit exclusions, mapped requirements, and acceptance criteria. | Slice-Work is complete when you meet its acceptance criteria, record verification evidence, and reconcile its contribution to parent requirements in a slice-completion record. Delivery and issue closure are tracked separately. |
| Phase | A named stage of work within a slice. It produces a required outcome that enables further work. Examples include Planning and Interface Design. | A phase ends when you meet its required outcome and any acceptance gate. Interface design always needs maintainer acceptance. You may mark other phases not applicable if you record a reason. New findings may require you to revisit a phase. |
| Session | A work session by a contributor or agent. It starts when you restore context and state an intended outcome. It ends with a handoff when you pause work or transfer responsibility. | A session ends at the recorded stop or handoff point, even if the active phase or slice remains incomplete. |

A session can span multiple phases or slices, and a single slice can cover several sessions. A chat exchange or phase transition alone does not end a session. Always record a handoff when pausing or transferring work; the session's last record can serve as the handoff (see [Session Entry and Exit](#session-entry-and-exit)). Finally, ending a session does not mark a phase, slice, or issue as complete.

## Applicability

This workflow is mandatory for all GitHub issue work in this repository, effective September 18, 2026. Apply it through every stage—from planning and implementation to verification, reconciliation, whole-issue review, and handoff. No task size or type makes it optional. You can scale phase outcomes to the task, but you must keep the mandatory design review and maintainer acceptance gate.

Only an explicit maintainer instruction can grant a scoped workflow [exception](#exceptions). Even then, design-review protections still apply. Record any [exception](#exceptions) in the relevant GitHub issue.


## Authoritative Records

The parent GitHub issue and its discussion track all scope, progress, and verification records. Maintain the [coverage checklist](workflow/planning.md#requirement-coverage) there. Project board status simply reflects that progress; see [Projects tracking](github-workflow.md#projects-tracking).

From your first session, record every session handoff as a comment in the GitHub issue. Post in the parent issue unless the slice has its own sub-issue. If it has a sub-issue, post the handoff there and link back to the parent's coverage checklist. Keep the parent issue updated with links to all sub-issue comments.

Keep current slice designs, decisions, execution evidence, and handoffs in GitHub issues. When a slice has a sub-issue, follow the ownership split under [Lightweight Slice Checklist](workflow/planning.md#lightweight-slice-checklist). Do not keep duplicate execution records across the parent and sub-issue.

Keep tentative proposals separate from accepted decisions. Maintain one current requirements coverage record in the parent issue. Record each complete design, decision, and verification result once in its owning issue. Future acceptance, completion, and handoff records should link to that source instead of repeating long narratives or evidence.

Each record states its required current-state fields and what is new. Do not
restate unchanged decisions, evidence, or questions. Handoffs and completion
records do not list what they supersede; the latest one is current.

**One record per milestone.** Post one comment for each milestone instead of
splitting related content: an accepted design (see
[Interface Design Review](workflow/design-review.md#interface-design-review)); a completed slice,
covering verification, reconciliation, and completion (see
[Slice Reconciliation](workflow/verification.md#slice-reconciliation)); and delivery, covering the merge
and branch cleanup (see [Publication and Integration](workflow/publish-and-close.md#publication-and-integration)).
A session that ends at a milestone uses that record as its handoff.

A link alone cannot prove a new acceptance, verification result, or milestone. Always list the subject, version or revision, and current status next to the link.

Recording an item once does not prevent you from replacing it with a consolidated version. Just name what it supersedes and keep the acceptance history under [requirements and approval](#requirements-and-approval). Once implemented, record lasting technical decisions into interface, schema, or decision documentation. Do not create competing copies of the scope.

## Requirements and Approval

Before proposing new or modified scope, restore the issue discussion, accepted decisions, relevant docs, and code facts. Requirements discovery must cover the problem, user journey, success metrics, boundaries, inputs, outputs, failure behavior, constraints, and acceptance examples. Reuse known answers, ask about key gaps or contradictions, and explain any dimension that does not apply. Use [slice-session](../../.agents/skills/slice-session/SKILL.md) and the shared [interview protocol](interview-protocol.md) to conduct discovery.

Present a versioned specification with stable requirement IDs, constraints, exclusions, acceptance criteria, examples, and categorized questions. The maintainer must explicitly approve this specification before you record it as accepted scope. A saved proposal remains a draft until approved. Silence, elapsed time, and draft publication do not count as acceptance.

The specification states **what** to deliver. The implementation plan states **how** to deliver those requirements through slices, design, and verification. The maintainer must accept the active slice's plan and design, usually in a single confirmation naming both subjects and versions.

If the plan was already accepted and has not changed, it does not need re-approval. However, you still need separate approval for the design. A roadmap assigns requirements to slices, but it does not approve a slice's design in advance.

The normal sequence follows these steps:

1. Accept and publish the specification.
2. Accept and publish the active-slice plan and design.
3. Prepare tests and begin implementation.

When resuming work, reuse any valid recorded approvals for their stated scope. Then, pick up at the missing decision or phase.

If design discovery reveals a product question, pause affected design work. Return to the requirement and get approval for its revised spec before making dependent design decisions. Keep unrelated accepted decisions intact.

Each key revision must list:

- The changed requirement IDs or decisions
- The reason for the change
- The record it replaces
- The approval required

Earlier approvals apply only to their original version and scope.

Read back every acceptance record (specification, plan, and design) and every
edit to an issue body, and compare it with your intended text. Check both the
acceptance scope and any preserved content. For other comments, such as
handoffs, completion records, and delivery notes, confirming that the post
succeeded, for example by its returned comment URL, is enough. A failed write is unsaved. A failed read-back leaves publication unverified.

If a write or read-back fails:

- Save the exact text and its status locally.
- Restore the current remote content.
- Retry within your existing authorization.

Keep accepted-but-unsaved discussion distinct from recorded acceptance. Do not start implementation until you publish and verify all required acceptance records.

### Handling Unanswered Questions

Discover requirements with [slice-session](../../.agents/skills/slice-session/SKILL.md) and design with [slice-design-review](../../.agents/skills/slice-design-review/SKILL.md). Both share the [interview protocol](interview-protocol.md). The rules below show how unanswered questions impact dependent work and when discovery is complete enough to present a proposal.

For both requirements and design, separate facts, maintainer decisions, agent recommendations, and unresolved assumptions. Classify each open question, map affected dependencies, and state what can move forward:

- A **blocking** question can alter behavior, contracts, or verification. It stops dependent design and implementation. Resolve it and get approval before starting that work.
- A **nonblocking** question does not change the contract or verification of current work. Record why the work is independent and when you need the answer. Reclassify the question if its impact changes.

An optional preference may include a proposed default, but silence does not make it an approved decision. Discovery ends once you can state, verify, and approve the design, and every remaining question has a classification, clear scope, and target resolution point.


## Phase Outcomes

| Phase | Outcome needed to advance |
| --- | --- |
| Planning | Accepted specification; proposed slice outcome, exclusions, mapped requirements, acceptance criteria, uncertainties, and verification approach |
| Interface design | Active-slice plan and concrete design explicitly accepted under [Interface Design Review](workflow/design-review.md#interface-design-review); acceptance scope, approved optional items, and classified questions published and verified before implementation |
| Test preparation | Reviewable success/failure cases, independent expectations, fixtures, and verification commands; executable tests where appropriate |
| Implementation | Reviewable changes satisfying the agreed contract, with relevant checks passing; an [implementation walkthrough](workflow/verification.md#implementation-walkthrough) given, or skipped at the maintainer's request |
| Integration verification | Evidence using real applicable boundaries, reconciliation against parent requirements, and a slice-completion record; a session handoff only if the session also ends |

### Advancing Through Phases

Advance only when you establish the current phase's outcome. Implementation requires settled acceptance criteria and contracts, recorded design approval, and a verification plan—all within the user's authorization. Honor dependency gates recorded in relevant issues before starting dependent work.

Ask the maintainer about unresolved product choices, scope changes, or reserved decisions. You do not need repeated permission for routine technical choices or progress within an accepted design. Other phases can be brief or marked not applicable if you record a reason under [Exceptions](#exceptions).

For refactoring, clearly define the behavior that must remain unchanged. Use mocks or fakes to isolate dependencies and test failures where helpful. Use real validators, storage adapters, or integration boundaries early; mock agreement alone does not prove integration correctness. Scale your checks to the change and follow the issue's verification requirements.

## Session Entry and Exit

When you start, read the full primary issue, past discussion, accepted decisions, and latest handoff comment. Identify the current slice and phase, then state your session goal. Use existing decisions rather than re-opening them without new evidence.

When you finish, record a handoff in the issue listed under
[Authoritative Records](#authoritative-records). If the session's last action
posted a record, such as an acceptance, slice-completion, or delivery record,
add a **Session ends** line and the handoff fields to that record instead of
posting a separate comment. Otherwise, post a short handoff comment.

A handoff states: the active slice and phase; the work location (branch,
commit, and PR, and whether changes are local, committed, or published); open
blockers and pending maintainer decisions; and the exact next step. Add other
fields, such as milestones, requirement status, or questions, only when they
changed in this session. Clearly separate recorded acceptance from draft ideas,
unsaved discussions, or unverified changes.

Summarize what changed in this session in a few lines and link to detailed
records instead of repeating them. Include commands, results, verifiers, skips,
and risks only if they are not recorded elsewhere. The handoff ends the session,
even if you stop halfway through a phase; a short conversation or phase shift
alone does not mark the end.

If your session covered multiple slices, list each slice and its final state. Post the specific handoff details in each execution issue, and link shared context instead of repeating it. If you posted a slice-completion comment earlier in the session, link to it from the handoff instead of retyping the evidence.

## Exceptions

The maintainer may grant limited exceptions to this workflow, but interface design review and explicit approval remain mandatory under current policy. The agent cannot skip the review or mark that phase as not applicable. You can make individual review items optional only after asking for and receiving explicit maintainer approval. A general request to simplify the work does not remove this requirement.

For other exceptions, record the scope, any brief reason given, and the requirements that still apply in the relevant issue. The maintainer does not need to justify an exception. You may mark other phases as not applicable as a normal judgment with a recorded reason; this does not remove required testing or allow unverified claims of completion. Exceptions apply only to the specified work.

Waiving this workflow does not automatically waive Issue-first, branch, testing, or merge rules; any override of those rules must be explicit.

## Workflow Review

Record proposed process improvements and their evidence in a relevant GitHub issue. Separate proposed changes from accepted ones. You must follow the current workflow until the maintainer explicitly approves a change or drops the requirement. Finishing a slice or issue does not change repository policy.
