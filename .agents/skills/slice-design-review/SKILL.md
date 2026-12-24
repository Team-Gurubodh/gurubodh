---
name: slice-design-review
description: Investigate Gurubodh implementation, discover consequential design choices, and prepare concrete slice plan/design reviews and acceptance records. Use for an initial design or material changes to an accepted design.
---

# Slice Design Review

The [interface design review](../../../docs/development/workflow/design-review.md#interface-design-review)
defines the required review areas, acceptance gate, and question handling.
This skill helps produce the review; it does not add approval requirements.

## Investigate and Discover Design Choices

Read the active slice's scope, mapped requirements, existing acceptance record,
and relevant implementation/contracts. Trace real callers and boundaries before
proposing modules or interfaces. For documentation, inspect authority, reading
routes, incoming links, retained instructions, and retirement destinations.

Before finalizing the proposal, read the shared
[interview protocol](../../../docs/development/interview-protocol.md). Account
for these topics using inspected facts, settled decisions, and informed choices;
explain any topic's inapplicability:

| Topic | What to establish |
| --- | --- |
| Compatibility | Behavior/interfaces to preserve and permitted breaking changes. |
| Abstractions, ownership, responsibilities | Existing or proposed abstractions and who owns each responsibility. |
| Interfaces and collaboration | Signatures, exchanged data, dependencies, and interactions. |
| Failure semantics | Errors, partial results, retries, and recovery ownership. |
| Persistence | State that survives interruption and its lifecycle. |
| Operational behavior | Invocation, configuration, observability, recovery, and maintenance. |
| Tradeoffs | Meaningful alternatives, consequences, and the recommendation. |

Ask about unresolved choices affecting behavior, contracts, or maintainer
preferences. Resolve routine implementation details through existing conventions
and the accepted design. If investigation exposes a product question, return it
to [slice-session](../slice-session/SKILL.md) and pause dependent design until the
affected requirement is settled and any revision accepted. Preserve unrelated
accepted decisions.

## Orient the Maintainer

Use the investigation to prepare the orientation required by
[Interface Design Review](../../../docs/development/workflow/design-review.md#interface-design-review)
before presenting design choices.

- Check your private memory, if you keep one, for the maintainer's familiarity
  with the area, recorded by GitHub handle, area, and level (new, partly
  familiar, or familiar). If there is no entry, ask in one sentence. After the
  orientation, implementation walkthrough, or comprehension check, update the
  entry when the maintainer says their familiarity changed or the discussion
  clearly shows it. Record only familiarity with project areas.
- If the component has a [how-it-works guide](../../../docs/components/README.md),
  start from it and check it against the code. Note any drift for the
  reconciliation update.
- Start from an entry point the maintainer recognizes, such as a CLI command,
  an API request, or a content import, and follow it through the layers the
  slice touches.
- For each abstraction on that path, state its responsibility and what it hands
  to the next one, with a `path:line` reference.
- Use a sequence or component diagram when more than two components interact.
  Label each arrow with the data that crosses the boundary.
- Name the constraints the current code places on the design, such as existing
  contracts, shared state, and failure handling.
- Mark inferences as inferences rather than inspected facts.
- Stay on the relevant path. Link component READMEs or guides for wider
  background instead of re-explaining them.

Invite questions and corrections before moving to design choices. If the
maintainer's understanding and the code disagree, resolve the difference with
evidence before building the proposal on it.

## Walk Through Design Decisions

Present the consequential choices found during investigation as stage 2 of the
[staged presentation](../../../docs/development/workflow/design-review.md#interface-design-review).

- Order decisions so that each one builds on those already settled; present
  foundational choices, such as where a responsibility lives, before dependent
  ones, such as its signature or error handling.
- Anchor each decision in the orientation: name the component or boundary it
  affects and show the relevant current code with a `path:line` reference.
- Describe each option by its effect on the system: what changes for callers,
  data, failure handling, persistence, and later work. Recommend one and give
  the reason.
- Ask following the [interview protocol](../../../docs/development/interview-protocol.md#ask-and-follow-through).
- After each answer, show its effect on the emerging design in a few lines,
  and keep a short running list of agreed decisions.

If a decision exposes a product question, handle it under
[Investigate and Discover Design Choices](#investigate-and-discover-design-choices).

## Prepare a Concrete Proposal

Use the [design format](../../../docs/development/templates/slice-records.md#design-and-acceptance)
to turn the inspected facts and discovery results into a concrete proposal.
Follow [Interface Design Review](../../../docs/development/workflow/design-review.md#interface-design-review)
for required content, presentation guidance, and approval to omit review items.
Use pseudocode when it clarifies consequential changes.
For instruction-only work, show the proposed wording and resulting records.

Fill the format's question table using
[Handling Unanswered Questions](../../../docs/development/slice-workflow.md#handling-unanswered-questions).

## Discuss and Record

Present the consolidated proposal in chat as stage 3 and incorporate maintainer
feedback.
Use the [interview protocol](../../../docs/development/interview-protocol.md#synthesize-and-resume)
to synthesize the discussion. For material revisions, follow
[Requirements and Approval](../../../docs/development/slice-workflow.md#requirements-and-approval)
and prepare the [revision format](../../../docs/development/templates/slice-records.md#material-revision).

Before asking for acceptance, offer the optional comprehension check from
[Interface Design Review](../../../docs/development/workflow/design-review.md#interface-design-review)
when it applies. Offer it once, in a sentence alongside the proposal, and do not
repeat the offer if the maintainer declines.

- For a prediction question, choose a concrete scenario on a path the slice
  changes, preferably a failure or boundary case. Ask what the system does and
  which component handles it. Avoid questions that can be answered by quoting
  the proposal.
- For an explain-back, ask for the main responsibilities and how they interact,
  not a restatement of every review area.
- Compare the answer with the design. Confirm what is right, explain any gap
  with a `path:line` reference or a diagram, and say whether the gap points to
  an unclear or incorrect proposal. If it does, revise the proposal before
  acceptance.

After acceptance, complete the design format's acceptance fields. Follow the
publication rules in
[Interface Design Review](../../../docs/development/workflow/design-review.md#interface-design-review).
Use [github-workflow](../github-workflow/SKILL.md#publish-specifications-and-decisions)
to publish and verify the complete design and acceptance record before implementation.
On resumption, compare new findings with that record; apply the same review
section's rules for material changes and
[Advancing Through Phases](../../../docs/development/slice-workflow.md#advancing-through-phases)
for routine choices within the accepted design.
