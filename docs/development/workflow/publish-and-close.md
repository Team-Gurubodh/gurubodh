# Slice Workflow: Publishing and Closing

## Publication and Integration

A slice may be ready for review while other issue requirements remain open. Prepare a linked PR describing the slice's scope, verification, documentation, and remaining work. Use the [PR template](../../../.github/PULL_REQUEST_TEMPLATE.md) and [GitHub conventions](../github-workflow.md#pull-requests). A draft PR can share unfinished work as long as you state its status accurately. Report the changes and any verification skips to the maintainer.

Use `Refs #<issue-number>` until whole-issue review and maintainer approval authorize closure under [Whole-Issue Completion](#whole-issue-completion). Only then can you use a closing reference.

Merge only after required checks and review pass. Agents need explicit maintainer instruction before merging, squashing, rebasing, or integrating into the target branch. Review approval, design acceptance, verification, publication, and issue closure do not count as instruction. After authorized integration, follow [branch cleanup](../github-workflow.md#branch-cleanup),
then post one short delivery note with the merge evidence and cleanup result.

## Whole-Issue Completion

Before asking to mark an issue complete, reread its full description and discussion. Compare every requirement against implementation, documentation, and verification evidence, including integration across separate slices. Every requirement must have evidence or explicit maintainer approval to remove it from scope. Do not silently defer anything.

Passing this review allows you to report verification evidence and request the maintainer's completion decision. Mark an issue complete and close it only after the maintainer explicitly confirms "implementation verified" and instructs you to close it. Record that confirmation and instruction in the issue. Your successful checks, design approval, publication, or delivery do not give this authorization. This rule applies to both sub-issues and parent issues.

If the maintainer authorizes closure while publication or delivery is pending, record those open steps and actions clearly. Closing an issue does not mean delivery has occurred, nor does it authorize a merge.
