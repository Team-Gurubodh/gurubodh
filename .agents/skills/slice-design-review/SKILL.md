---
name: slice-design-review
description: Investigate Gurubodh implementation, discover consequential design choices, and prepare concrete slice plan/design reviews and acceptance records. Use for an initial design or material changes to an accepted design.
---

# Slice Design Review

[Interface Design Review](../../../docs/development/workflow/design-review.md#interface-design-review) sets the stages, review areas, and acceptance; this is how to do them well.

## Investigate and Discover Design Choices

Read the slice's requirements, acceptance record, code, and contracts, and trace real callers and boundaries before proposing anything. For documentation work, check authority, reading routes, incoming links, what is kept, and where retired text goes. Use the [interview protocol](../../../docs/development/interview-protocol.md) for open choices; a product question goes back to [slice-session](../slice-session/SKILL.md).

## Orient the Maintainer

- Check private memory for familiarity by GitHub handle, area, and level (new, partly familiar, familiar), or ask in one sentence. Update it when the discussion shows a change. Record only familiarity with project areas.
- Start from the component's [how-it-works guide](../../../docs/components/README.md) if it has one, check it against the code, and note drift.
- Begin at an entry point the maintainer knows (CLI command, API request, content import) and follow it through the layers, saying what each abstraction does and hands on.
- Label diagram arrows with the data they carry, name the constraints the current code imposes, and mark inferences as inferences.

Invite corrections, and settle disagreements with evidence before building on them.

## Walk Through Design Decisions

- Take foundational choices first, such as where a responsibility lives.
- Tie each to a component and code the maintainer has seen.
- Describe options by their effect on callers, data, failures, persistence, and later work; recommend one.
- After each answer, show its effect and update a short list of agreed decisions.

## Prepare a Concrete Proposal

Use the [design format](../../../docs/development/templates/slice-records.md#design-and-acceptance). Add short signature sketches, pseudocode, or a sequence diagram where they help. For instruction-only work, show the proposed wording.

## Discuss and Record

For a comprehension check, prefer a failure or boundary scenario that cannot be answered by quoting the proposal. Explain any gap with code or a diagram, and fix the proposal if the gap is its fault. After acceptance, publish through [github-workflow](../github-workflow/SKILL.md#publish-specifications-and-decisions). Material revisions use the [revision format](../../../docs/development/templates/slice-records.md#material-revision).
