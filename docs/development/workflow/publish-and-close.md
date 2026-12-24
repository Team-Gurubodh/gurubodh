# Slice Workflow: Publishing and Closing

## Publication and Integration

A slice can go to review while other requirements are open. Open a linked PR using the [PR template](../../../.github/PULL_REQUEST_TEMPLATE.md) and [GitHub conventions](../github-workflow.md#pull-requests), stating scope, verification, documentation, and remaining work. Mark unfinished work as draft, and report changes and skipped checks to the maintainer. Use `Refs #<issue-number>` until closure is authorized.

Merge only after required checks and review pass **and** the maintainer explicitly instructs it. Review approval, design acceptance, verification, publication, and closure are not that instruction. Then do [branch cleanup](../github-workflow.md#branch-cleanup) and post a short delivery note with merge and cleanup evidence.

## Whole-Issue Completion

Before asking to complete an issue or sub-issue, reread it and its discussion, and compare every requirement with implementation, documentation, and verification evidence, including integration between slices. Each needs evidence or explicit approval to remove it; defer nothing silently.

Then report the evidence and ask the maintainer for the completion decision. Close only when they explicitly confirm "implementation verified" and instruct closure, and record both. If they authorize closure while publication or delivery is pending, record the open steps. Closing is not delivery and does not authorize a merge.
