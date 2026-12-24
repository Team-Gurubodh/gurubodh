# Slice Workflow: Planning

## Lightweight Slice Checklist

Record these details for each active slice in the parent issue (unless the slice has its own sub-issue):

- Slice ID, outcome, and exclusions.
- Covered requirement references and acceptance criteria.
- Boundaries, accepted contracts, maintainer acceptance, approved optional review items, and open design questions with affected work.
- Verification plan, including integration checks.
- Current phase and status.
- Evidence of completion and remaining parent requirements.

Use this checklist in the existing GitHub issue templates. You do not need a separate template or sub-issue for every slice.

Start with slices in the parent issue. Promote a slice to a sub-issue when it needs independent ownership, substantial separate discussion, or its own delivery tracking. Keep its slice ID and parent requirement mapping. Multiple sessions alone do not require a sub-issue.

After promotion:

- The parent keeps the slice ID, brief outcome/exclusions summary, requirement mapping, current phase and status, remaining parent obligations, and links to the sub-issue and its verification evidence.
- The sub-issue owns the detailed checklist, design record, questions, verification plan, execution discussion, and session handoffs. Link the existing parent discussion when moving ownership. Do not keep competing copies.

## Requirement Coverage

Before starting the first slice, read the entire parent issue and discussion. Check all requirements, constraints, and exclusions outside the acceptance-criteria boxes.

Assign stable requirement references, slices, statuses, and evidence in one parent checklist. Assign every requirement to a slice or explicit follow-up work. Do not leave any requirement unassigned. You may refine later slices, but keep traceability when splitting or regrouping them.

Tracking a requirement in another slice or issue does not remove it from the parent issue. The requirement stays open until evidence satisfies it or the maintainer explicitly approves removing it from scope. Record this scope decision in the parent. A follow-up link alone is not enough.

Use clear statuses like pending, in progress, partial, and satisfied. Mark a requirement satisfied only with implementation, documentation, and verification evidence. Shared requirements need both incremental evidence and a final check across the completed issue.
