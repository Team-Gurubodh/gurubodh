---
name: slice-session
description: Restore Gurubodh issue work, discover requirements, prepare specifications and slice coverage, and hand off sessions. Use at entry, resumption, requirements planning, or pause; unrelated read-only questions do not need this skill.
---

# Slice Session

The [slice workflow](../../../docs/development/slice-workflow.md) sets the rules; this is how to restore and record context.

## Start or Resume

1. Follow [Session Entry](../../../docs/development/slice-workflow.md#session-entry-and-exit). With a sub-issue, read it and the parent's coverage. Use [github-workflow](../github-workflow/SKILL.md) for issue operations.
2. Compare the handoff with the actual branch, worktree, commits, and PR. Preserve unrelated and uncommitted work.
3. Find where acceptance stops and which questions are open, then pick the work and follow the [reading route](../../../docs/development/slice-workflow.md#reading-route).

## Discover Requirements and Plan Coverage

For new or materially revised scope, use the [interview protocol](../../../docs/development/interview-protocol.md) and cover the dimensions in [Requirements and Approval](../../../docs/development/slice-workflow.md#requirements-and-approval). Ask only about real gaps.

Write a versioned [specification](../../../docs/development/templates/slice-records.md#requirements-specification), get it approved, and publish it through [github-workflow](../github-workflow/SKILL.md#publish-specifications-and-decisions). Then propose slices in the [coverage format](../../../docs/development/templates/slice-records.md#parent-coverage-and-slice-plan), and design the active one with [slice-design-review](../slice-design-review/SKILL.md).

## Keep Execution Records Useful

Update the existing coverage checklist rather than starting another, and keep IDs stable. At each phase change, check the [phase outcome](../../../docs/development/slice-workflow.md#phase-outcomes) and record evidence, skips, and remaining work. After reconciliation, use the [slice-completion format](../../../docs/development/templates/slice-records.md#slice-completion).

## Pause or Transfer

Compare recorded state with the checkout, commits, and PR, then fill the [handoff fields](../../../docs/development/templates/slice-records.md#session-handoff) as [Session Exit](../../../docs/development/slice-workflow.md#session-entry-and-exit) describes. Confirm the post succeeded. If it fails, save the text locally and report that it is unposted.
