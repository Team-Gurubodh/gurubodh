# Slice Workflow: Implementation and Verification

### Implementation Walkthrough

Before the PR is marked ready, walk the maintainer through the changes in chat against the accepted design, ideally along the orientation's path, with `path:line` references. Call out:

- differences from the design and why (a material one needs [approval](../slice-workflow.md#requirements-and-approval) first);
- code the design did not name, and why it was needed;
- how tests map to the accepted examples.

Scale it to the slice; skip it if the maintainer says so. It is not an approval step or required record, and does not replace verification or PR review.

## Slice Reconciliation

After each slice:

1. Link evidence to the requirements it satisfies, and mark partial and remaining work.
2. Assign new gaps to follow-up work, with maintainer agreement before official scope changes.
3. If the slice changed a component's layers, abstractions, responsibilities, or main sequences, propose an update to its [how-it-works guide](../../components/README.md), or a new guide. Include approved wording in the slice's PR.
4. Pick the next slice.

Then post one slice-completion comment in the slice issue: slice ID, acceptance results, requirement mapping, status, remaining work, and next step. Link evidence recorded earlier; include commands, results, verifier, skips, uncertainty, and decisions only if not already recorded. This does not end the session or close the issue.

## Verification and Delivery Status

Record these separately, with evidence or "pending". They can happen in any order.

| Status | Meaning |
| --- | --- |
| Implementation verified | Acceptance criteria and required checks pass, even if uncommitted. Name the verifier. An agent's evidence does not replace the maintainer's closing confirmation. |
| Published for review | Reviewers can access the changes, usually a pushed branch and PR. A status comment is not publication. |
| Delivered | The result reached the target the issue defines, such as merged to main or deployed. Verifying, opening a PR, or closing does not prove it. |

Use the component's documented checks, starting from the [repository commands](../../../README.md#repository-commands). Record each skipped check, why, and what remains uncertain. A skip is not a pass: resolve it or get maintainer approval before closing. None of these statuses permits merging or deploying.
