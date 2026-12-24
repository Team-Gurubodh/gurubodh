---
name: github-workflow
description: Carry out Gurubodh issue, branch, commit, PR, Projects, and evidence operations under the accepted slice workflow. Use when those GitHub or repository operations are needed; unrelated read-only questions do not need this skill.
---

# GitHub Operations

The [slice workflow](../../../docs/development/slice-workflow.md) sets authorization; [GitHub conventions](../../../docs/development/github-workflow.md) set mechanics.

## Read and Update Issues

`gh issue view <number> --json title,body,comments,projectItems` reads an issue; equivalent connected tools are fine. Create issues from the matching repository template. Edit the current body without disturbing other content. Write comments and PR text to a file and pass `--body-file`. For Projects, follow [Projects tracking](../../../docs/development/github-workflow.md#projects-tracking): check whether automation already moved the item, and report failures.

## Publish Specifications and Decisions

This records decisions; it does not make them. Fetch current content, fill the [record format](../../../docs/development/templates/slice-records.md), publish it, and apply the [read-back rule](../../../docs/development/slice-workflow.md#requirements-and-approval). Before retrying an uncertain write, check that it did not already succeed.

## Locate and Preserve Work

Check `git status --short --branch`, history, and any recorded PR before switching. Resume the issue branch, or create one by [branch conventions](../../../docs/development/github-workflow.md#branches). Never reset or stage unrelated changes.

## Prepare Commits and PRs

Check the diff against accepted scope, stage only intended files, review the staged diff, and use [commit syntax](../../../docs/development/conventional-commits.md). Publish the PR under [publication and integration](../../../docs/development/workflow/publish-and-close.md#publication-and-integration), then verify branch, URL, title, body, and checks.

Until closure is authorized, keep closing keywords away from issue numbers in PRs and commits; negating one ("does not close") still links. Before merging, run `gh pr view <number> --json closingIssuesReferences` and remove unintended links. If an issue closes by mistake, reopen it and record the correction.

## Integrate, Clean Up, and Close

Merge only as [authorized](../../../docs/development/workflow/publish-and-close.md#publication-and-integration), verify the result, and do [branch cleanup](../../../docs/development/github-workflow.md#branch-cleanup). For closure, follow [whole-issue completion](../../../docs/development/workflow/publish-and-close.md#whole-issue-completion). Then verify the issue and board state. Never report a failed command as done.
