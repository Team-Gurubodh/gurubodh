# Slice Workflow: Implementation and Verification

### Implementation Walkthrough

When implementation is complete, and before the PR is marked ready for review,
walk the maintainer through the changes in chat against the accepted design.
Where possible, follow the same path as the orientation. For each changed
module, abstraction, or interface, show where the accepted design is realized,
with `path:line` references. Call out:

- Differences from the accepted design and their reasons. If a difference is
  material, handle it as a material revision under
  [requirements and approval](../slice-workflow.md#requirements-and-approval) before publishing
  the changes for review.
- Code the design did not name, such as new helpers, modules, or configuration,
  and why it was needed.
- How the tests map to the accepted success and failure examples.

Scale the walkthrough to the slice. Shorten or skip it when the maintainer says
so. The walkthrough is neither an approval step nor a required issue record,
and it does not replace verification evidence or PR review.

## Slice Reconciliation

After every slice:

1. Link evidence to the requirements it satisfies.
2. Mark partial progress and remaining work explicitly.
3. Identify uncovered requirements or new gaps and assign them to follow-up work. Get maintainer agreement before changing official scope.
4. Propose updates to the [how-it-works guide](../../components/README.md) of each
   component the slice changed, drawing on the slice's orientation and
   implementation walkthrough. If the component has no guide, propose creating
   one. After the maintainer approves the wording, include it in the slice's PR.
   Skip this step when the slice did not change the component's layers,
   abstractions, responsibilities, or main sequences.
5. Pick the next slice from remaining requirements.

After integration checks, post one slice-completion comment in the slice issue. It covers verification, reconciliation, and completion; do not post separate verification or reconciliation comments. Include the slice ID, acceptance-criteria results, requirement mapping, current status, remaining parent work, and next steps.

Link to any earlier issue record that contains commands, test results, verifier name, skips with reasons, remaining uncertainty, and decisions. Include those details here only if you have not recorded them elsewhere. Briefly summarize new evidence or changed results and link to the source. Do not copy full test logs or long stories that exist elsewhere. This comment records that slice execution is complete. It does not end the session or close the issue.

If your session ends here, this comment also carries the session handoff; see [Session Entry and Exit](../slice-workflow.md#session-entry-and-exit).

## Verification and Delivery Status

Record these milestones separately for each slice and the issue, with evidence
and any pending milestone made explicit:

| Status | Meaning and evidence |
| --- | --- |
| Implementation verified | The implementation or documentation satisfies its acceptance criteria and required checks, with evidence recorded. Changes may still be local and uncommitted. Identify who verified the work. The agent's evidence cannot replace the maintainer's final approval needed to close the issue. |
| Published for review | Reviewers can access the changes, usually in a pushed branch and linked PR. A status comment alone does not publish repository changes. |
| Delivered | The result reached its required target, with evidence—for example, merged into the main branch or deployed as required. Define that target in the issue. Do not assume delivery just because you completed verification, created a PR, or closed the issue. |

Use the component's documented checks: start with [repository commands](../../../README.md#repository-commands), the [CMS README](../../../apps/gurubodh-cms/README.md), the [content CLI README](../../../tools/gurubodh-cli/README.md), or the relevant guide. Record commands, results, who verified them, and evidence.

For any skipped check, record exactly what was skipped, why, and the remaining uncertainty. A skip is not a pass. Resolve required verification gaps or get explicit maintainer approval before closing the issue.

These milestones do not need to happen in a fixed order. For example, you can publish a draft PR before finishing verification. Always distinguish between technical verification, maintainer confirmation, publication, delivery, and issue closure. None of these statuses gives you permission to merge or deploy.
