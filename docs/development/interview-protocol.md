# Discovery Interviews

How to discover or revise requirements and design. The [slice workflow](slice-workflow.md#requirements-and-approval) sets the rules. Restoring accepted work does not restart discovery.

## Establish What Is Known

Read the issue and code before asking. Reuse established answers, and reopen a decision only on new evidence, which you explain.

## Ask and Follow Through

- Usually ask one question at a time; group two or three only if the answers stay distinct.
- For a real decision, give options, consequences, and your recommendation, and allow a free answer. Ask openly when options would narrow discovery.
- Settle routine details from repository conventions.
- Follow consequences: "retry failed imports" still leaves open whether completed writes survive, how duplicates are prevented, and what counts are reported.
- Test understanding with success, failure, and boundary examples. State contradictions; do not silently pick a side.
- Classify open questions as [the workflow describes](slice-workflow.md#handling-unanswered-questions).

## Synthesize and Resume

When discovery is complete, present one full synthesis for acceptance; before then, show only what changed. State actor, trigger, behavior, and observable result, define terms that could shift scope, and use the [record formats](templates/slice-records.md) rather than copying the transcript. If discussion pauses, record the true status and open questions.

The approach is adapted from Google Gemini Conductor (see the [accepted adaptation](https://github.com/Team-Gurubodh/gurubodh/issues/365#issuecomment-5825656990)).
