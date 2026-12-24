# Slice Workflow: Design Review

### Interface Design Review

Before coding, inspect the current code. Orient the maintainer to the affected
area as it works today, then present your design in chat for maintainer review.
Show the contract and the supporting code structure. Clearly mark existing
behavior, proposed changes, and open questions.

**Orientation.** Before the proposal, explain in chat how the affected part of
the system currently works: the components and layers involved, the main
abstractions and their responsibilities, how data and control flow between
them, and which code calls which. Ground the explanation in the code with
`path:line` references, and include a diagram (for example, Mermaid) when more
than two components interact. Cover only what the slice touches or depends on,
at a depth suited to the maintainer's familiarity.
To judge familiarity, use your own private memory of the maintainer if you keep
one; otherwise, ask the maintainer briefly before orienting. Do not record
familiarity in the repository or in issues. Shorten or skip the
orientation when the maintainer says the area is already familiar. Orientation
is neither an approval step nor a required issue record. If it reveals a fact
that contradicts an accepted requirement or decision, handle it as a new
finding under [requirements and approval](../slice-workflow.md#requirements-and-approval).

**Staged presentation.** Present the design in chat in three stages:

1. **Orientation**, as described above.
2. **Design decisions.** Present each consequential choice one at a time, or in
   small groups of independent choices. Show the current code it affects, the
   options and their consequences for the system, and your recommendation.
   Routine details that follow existing conventions are not presented as
   decisions.
3. **Consolidated proposal.** Present one complete proposal that addresses
   every review area below. State decisions agreed in stage 2 briefly instead
   of repeating their discussion.

Decisions agreed in stage 2 are inputs to the proposal, not separate
acceptances; the maintainer accepts the consolidated proposal. When a slice has
at most one consequential decision, stages 2 and 3 may be combined. Staging
changes only the conversation; the published design record keeps the content
required below.

**Comprehension check (optional).** After the consolidated proposal and before
acceptance, offer a short comprehension check when the slice adds abstractions,
changes how components collaborate, or changes failure behavior, and whenever
the maintainer asks for one. The maintainer may explain the design back in
their own words, or answer two or three questions that ask them to predict how
the system behaves in a specific scenario. The check supports understanding; it
is not an assessment. A gap is a cue to explain further, or a sign that the
proposal itself is unclear or wrong. The maintainer may decline, and declining
does not affect acceptance. The check is neither an approval step nor a
required issue record.

Before finalizing the proposal, investigate compatibility, abstractions and their responsibilities, interfaces, failure semantics, persistence, operational behavior, and tradeoffs. Use [slice-design-review](../../../.agents/skills/slice-design-review/SKILL.md) and the [interview protocol](../interview-protocol.md) to resolve key choices. Reuse settled answers and explain skipped topics. Handle routine technical details using existing conventions and the accepted design.

Get explicit maintainer approval for the active slice's plan and design before starting implementation. Record the confirmation along with its source, subjects, versions, and scope under [requirements and approval](../slice-workflow.md#requirements-and-approval). Spec approval does not count as design acceptance. You cannot skip or mark this review phase as not applicable.

| Review area | Details to present |
| --- | --- |
| Modules | Names and paths of modules being added or edited, affected abstractions within them, and why the change belongs there. |
| Abstractions and responsibilities | Classes, interfaces, data types, or other relevant abstractions being added or edited; their main responsibilities, and changes from the existing design. |
| Functions and interfaces | Functions being added or edited, with proposed signatures, parameter and return types, relevant errors, and side effects. Show before and after for changed interfaces and contracts. If the same change applies to several internal functions, list them and explain the shared change to their signatures and behavior once. Explain any differences separately. |
| Collaboration | Which abstractions call or depend on which others, what data crosses each boundary, and who owns validation, orchestration, persistence, or other relevant responsibilities. |
| Contract and examples | Inputs, outputs, ownership, validation, errors, compatibility, and relevant cross-component behavior, illustrated by typical success and relevant failure cases. |
| Rationale and open decisions | Assumptions, alternatives considered, tradeoffs, the recommendation and its reasons, and questions requiring maintainer judgment. |

Use a module or abstraction table with short signature sketches where helpful. Add a sequence diagram or interaction example to clarify how components collaborate. Show how the active slice changes behavior and code structure, referencing accepted requirements and existing contracts.

In the proposal, reference unchanged background details rather than repeating
them; the orientation covers that background in conversation. Describe new or changed contracts, responsibilities, failure behavior, compatibility, and key tradeoffs directly in the proposal. For major refactors, group repeated mechanical edits only if you name the affected functions, describe the shared transformation, and explain any changed contracts or failures. Include representative success and failure examples, but keep full test output in verification records.

Match detail to the slice's needs—there is no fixed word limit. Address every review area listed above. If an area seems unnecessary, explain why and ask the maintainer to approve skipping it. Record that approval in the issue. If prose-only changes require no code updates, state that no functions change. Finally, confirm when existing abstractions suffice instead of creating new ones to fill out the template.

Incorporate the maintainer's feedback from each stage.
Before implementation, publish the accepted design once, in a single comment
in the parent or execution sub-issue under
[Authoritative Records](../slice-workflow.md#authoritative-records) that contains the complete
design and the acceptance fields below. Publish a proposed version only if the
session pauses before acceptance; a later acceptance comment may then link to
it while it remains current.

The acceptance record must include:
- Maintainer confirmation and source
- Accepted plan, design versions, and scope
- Exact clarifications or changed sections
- Superseded records
- Approved optional items
- Unresolved questions, affected work, and allowed independent work

Clarifications that materially change the accepted contract must follow the versioning and approval rules under [requirements and approval](../slice-workflow.md#requirements-and-approval). Calling a change a "clarification" does not bypass these rules.

If the linked proposal and clarifications cannot reconstruct the accepted design, publish a single consolidated version. Include an explicit supersession link and preserve the acceptance history. Link existing specifications instead of copying them.

Classify remaining questions under [discovery questions](../slice-workflow.md#handling-unanswered-questions). Publish and verify the complete design and its acceptance record before starting implementation.

Independent work within the same slice may proceed only if the maintainer's accepted design explicitly covers it and no unresolved blocking question blocks it. The acceptance record must define that boundary. Future slices require their own concrete design records; linking this workflow alone is not enough.

If implementation reveals a material change to reviewed interfaces, responsibilities, or collaboration, pause to discuss the design and get approval for the updates. Update the issue record before making that change.
