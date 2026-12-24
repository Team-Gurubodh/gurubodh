# Gurubodh Documentation

<doc_index>
This directory is the project knowledge base for humans and AI agents.
Keep `AGENTS.md` short and route durable project knowledge here.
</doc_index>

## Start here

Read only the route relevant to your work. The project preserves Sanatan Dharma
lectures and transcripts; today the repository provides a CMS and preparation
and seed-data tools. Reading, chat, and retrieval applications are future work.

| Your goal | Essential reading, in order |
| --- | --- |
| Understand the project | [Purpose and goals](goals.md) → [current system map and domain vocabulary](architecture.md#system-context) → [limitations relevant to your work](limitations.md) |
| Set up your component | Choose the [CMS local recipe](../apps/gurubodh-cms/README.md#setup), [content-preparation CLI](../tools/gurubodh-cli/docs/getting-started.md), [seed-data CLI](../tools/seed-data-cli/README.md#setup), or [PostgreSQL DBA guide](../database/postgres/gurubodh-cms/README.md). [Web](../apps/gurubodh-web/README.md) and [chat](../apps/gurubodh-chat/README.md) are placeholders, not runnable setup options. |
| Make your first contribution | [Contributing](../CONTRIBUTING.md) → [slice workflow and activity route](development/slice-workflow.md) → [GitHub conventions](development/github-workflow.md); use the chosen component guide's verification commands ([CMS](../apps/gurubodh-cms/README.md#common-commands), [content CLI](../tools/gurubodh-cli/docs/getting-started.md), [seed data](../tools/seed-data-cli/README.md#end-to-end-checklist)). |

Everything below is reference material. You do not need to read the ADR archive,
task history, or pilot handoffs to get started.

## Which source answers which question?

| Question | Source and status |
| --- | --- |
| What works now? | Maintained component guides, executable schemas, code/tests, and applicable [interface contracts](interfaces/README.md). If they disagree, report the command, observed behavior, and conflicting link in a GitHub issue; reconcile documentation and implementation through that issue. Prose does not override executable behavior. |
| Why was a choice made? | [ADRs](adr/README.md) and [decisions](decisions/README.md): **Accepted** records a decision, **Proposed** remains undecided, **Superseded** points to a replacement. Acceptance alone does not prove implementation or deployment. |
| What is authorized or delivered? | The relevant GitHub issue and discussion own scope, execution evidence, and latest delivery status. Follow the [maintained links to GitHub-only contracts](decisions/README.md#records-on-github); scoped documentation exceptions still apply. |
| What was explored or done previously? | [Task records](tasks/README.md) and archived handoffs provide historical context, not proof of current behavior or authorization for future work. [Decision-0008](decisions/0008-mandatory-slice-workflow.md) records repository-wide adoption of the slice workflow under #355; current session handoffs live in GitHub issue comments. |

## Core Documents

- [goals.md](./goals.md) - active goals, non-goals, and project direction.
- [architecture.md](./architecture.md) - current system architecture and boundaries.
- [limitations.md](./limitations.md) - known limitations, risks, and constraints.
- [AGENTS.md](../AGENTS.md) - universal agent entry point, instruction authority, and reading route.
- [Skill catalogue](../.agents/skills/README.md) - operational assistance by issue activity.
- [Discovery interviews](development/interview-protocol.md) - shared requirements and design questioning procedure.
- [Slice record formats](development/templates/slice-records.md) - specifications, coverage, plan/design acceptance, revisions, and execution records.
- [development/](./development/README.md) - contributor workflow guides for GitHub, pull requests, and Conventional Commits.
- [Slice workflow](./development/slice-workflow.md) - mandatory execution workflow for all GitHub issues, including phase outcomes, coverage, and session handoffs.
- Slice workflow phase files: [planning](./development/workflow/planning.md), [design review](./development/workflow/design-review.md), [implementation and verification](./development/workflow/verification.md), and [publishing and closing](./development/workflow/publish-and-close.md).

## Records

- [adr/](./adr/README.md) - architectural decision records for durable architecture choices.
- [decisions/](./decisions/README.md) - operational, process, or product decisions that are not full ADRs.
- [interfaces/](./interfaces/README.md) - lightweight interface contracts for data and workflow boundaries between subsystems.
- [tasks/](./tasks/README.md) - existing task briefs and retained execution history; new handoffs belong in GitHub issue comments.
- [components/](./components/README.md) - how-it-works guides for implemented components; they grow with slice work.

## Templates

Use these authoritative templates when creating new records:

- [ADR template](./templates/adr-template.md)
- [Decision template](./templates/decision-template.md)
- [Task template](./templates/task-template.md) - reference for existing task records; do not create new records for slice-workflow work.

## Documentation Maintenance

Follow [AGENTS.md](../AGENTS.md#essential-rules) for documentation updates.
Choose the appropriate home:

| Content | Home |
| --- | --- |
| High-level project navigation and common commands | Root README |
| Component map, connections, data ownership, implementation status | [Architecture overview](architecture.md) |
| Internal structure of one component: layers, abstractions, main sequences | [How-it-works guides](components/README.md) |
| Rationale, tradeoffs, reconsideration triggers | [ADRs](adr/README.md) and [decisions](decisions/README.md) |
| Operational, process, or product decisions | [Decisions](decisions/README.md) |
| Cross-component semantics and consumer obligations | [Interface contracts](interfaces/README.md) |
| Structural fields, algorithms, constants, detailed runtime behavior | Schemas and code linked from component guides |
| Setup, commands, recovery | Component guides |
| Current designs, acceptance, execution evidence, completion, handoffs | GitHub issue under the [slice workflow](development/slice-workflow.md#authoritative-records) |
| Existing task history | [Task archive](tasks/README.md) |

Prefer links over repeated content. Use readable Markdown; small XML-style
blocks are optional for concise agent-facing metadata or instructions.
