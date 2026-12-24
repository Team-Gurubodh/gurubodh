# Slice Workflow: Planning

## Lightweight Slice Checklist

For each active slice, record in the existing issue:

- Slice ID, outcome, and exclusions.
- Requirements covered and acceptance criteria.
- Boundaries, accepted contracts and acceptance record, optional review items, and open questions.
- Verification plan, including integration checks.
- Phase, status, completion evidence, and remaining parent requirements.

Keep slices in the parent issue. Promote one to a sub-issue only when it needs its own ownership, substantial discussion, or delivery tracking; extra sessions alone do not justify it. After promotion, the parent keeps the slice ID, a short summary, requirement mapping, status, remaining obligations, and links. The sub-issue owns the detailed checklist, design, questions, verification plan, and handoffs.

## Requirement Coverage

Before the first slice, read the whole parent issue and discussion, including requirements and constraints outside the acceptance checkboxes. In one parent checklist, give each requirement a stable ID, slice or follow-up, status (pending, in progress, partial, satisfied), and evidence. Leave none unassigned, and keep traceability when slices are split or regrouped.

A requirement moved to another slice or issue stays open until evidence satisfies it or the maintainer approves removing it, recorded in the parent. A follow-up link is not enough. "Satisfied" needs implementation, documentation, and verification evidence; shared requirements also need a final check across the whole issue.
