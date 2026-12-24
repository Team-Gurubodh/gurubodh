# Slice Workflow: Design Review

### Interface Design Review

Before coding, inspect the code and present the design in chat in three stages. When there is at most one consequential decision, combine stages 2 and 3.

**1. Orientation.** Explain how the affected part works today: components, layers, main abstractions and their responsibilities, data and control flow, and who calls what. Use `path:line` references, and a diagram when more than two components interact. Cover only what the slice touches. Match the depth to the maintainer's familiarity, from your private memory or a brief question; never record familiarity in the repository or issues. Shorten or skip it on request. It is neither an approval step nor a required record. If it contradicts an accepted requirement, treat that as a change under [requirements and approval](../slice-workflow.md#requirements-and-approval).

**2. Design decisions.** Present consequential choices one at a time, or a few independent ones together: the code affected, the options and their effects, and your recommendation. Do not present routine, convention-following details as decisions.

**3. Consolidated proposal.** One complete proposal. State the stage 2 decisions briefly; they are not accepted until the proposal is. Investigate compatibility, responsibilities, interfaces, failures, persistence, operations, and tradeoffs, and cover every area:

| Review area | Present |
| --- | --- |
| Modules | Paths added or edited, affected abstractions, and why the change belongs there. |
| Abstractions and responsibilities | Classes, interfaces, and types added or edited, their responsibilities, and what changes. |
| Functions and interfaces | Signatures, types, errors, and side effects, with before and after for changes. Describe an identical change to several internal functions once, listing them and any differences. |
| Collaboration | Who calls or depends on whom, data crossing boundaries, and who owns validation, orchestration, and persistence. |
| Contract and examples | Inputs, outputs, validation, errors, compatibility, with success and failure examples. |
| Rationale and open decisions | Assumptions, alternatives, tradeoffs, recommendation, and questions for the maintainer. |

Size the detail to the slice. To omit an area, explain why, get the maintainer's approval, and record it. Say so when no functions change or existing abstractions suffice.

**Comprehension check (optional).** Before acceptance, offer one, once, when the slice adds abstractions, changes collaboration or failure behavior, or the maintainer asks. They explain the design back or predict behavior in two or three scenarios. It supports understanding; it is not a test, approval step, or required record. A gap may mean the proposal is unclear or wrong. Declining has no effect on acceptance.

**Acceptance.** Incorporate feedback, then get explicit approval of the plan and design. Publish them in one comment in the slice's issue, with:

- the maintainer's confirmation and its source;
- the accepted versions and scope, and exact clarifications;
- superseded records and approved omissions;
- unresolved questions, the work they affect, and what may proceed anyway.

Publish an unaccepted proposal only if the session pauses. If linked proposals and clarifications cannot reconstruct the design, publish one consolidated version. Work may proceed only within the boundary the accepted record states; each later slice needs its own design. A material change to interfaces, responsibilities, or collaboration during implementation needs approval and an updated record before the change is made.
