# AGENTS.md

Start here before working in this repository. Gurubodh contains a Strapi CMS,
content and seed-data tools, PostgreSQL infrastructure, and planned web/chat apps.

## Authority

Follow maintainer instructions when they apply. For each kind of work, this file identifies the repository document the agent must follow.

| Source | Owns |
| --- | --- |
| This file | Entry route, authority, and essential repository rules |
| [Slice workflow](docs/development/slice-workflow.md) and its [phase files](docs/development/workflow/), which have the same authority | GitHub issue lifecycle, collaboration, approval gates, coverage, verification, handoffs, and completion |
| Relevant GitHub issue and discussion | Complete task scope, accepted designs, execution decisions, and evidence |
| Applicable technical references | Architecture, schemas, interfaces, and component commands. Read what is relevant, without asking, but never instead of reading the code: documentation can lag behind it.|
| [GitHub conventions](docs/development/github-workflow.md) | Issue, branch, commit, PR, and cleanup mechanics |

Skills, templates, tutorials, and indexes support these sources; they do not
override them. Use existing conventions where the sources leave a choice.
If instructions conflict or intent is unclear, clarify before changing the
affected work. Do not infer authorization from historical records.

## Classify and Read

- **Unrelated read-only question:** read the relevant sources and answer.
- **GitHub issue work**, including planning and investigation: read the
  [slice workflow](docs/development/slice-workflow.md), then
  [slice-session](.agents/skills/slice-session/SKILL.md). Follow that route to
  the issue, accepted decisions, latest handoff, and current phase's resources. Before
  starting a phase, read its file as named in the workflow's
  [Reading Route](docs/development/slice-workflow.md#reading-route).
- **Tracked-file or repository-state change without an issue:** stop before
  changing the repository and ask whether to create an issue. Then use the
  issue-work route.

Read applicable `SKILL.md` files directly even if your agent has no automatic
skill discovery. Read only the technical references relevant to the task:

| Need | Read |
| --- | --- |
| Project map and commands | [README.md](README.md) |
| Documentation or component guide | [docs/README.md](docs/README.md) |
| Architecture and decision context | Start from the issue, accepted design, latest handoff, and code. Read the relevant parts of [Architecture](docs/architecture.md), [ADRs](docs/adr/README.md), and [decision records](docs/decisions/README.md); do not browse them routinely. |
| Scope, roadmap, or priority decision | [Goals](docs/goals.md) |
| Behavior near a known constraint | [Limitations](docs/limitations.md) |
| How a touched component works internally | Its [how-it-works guide](docs/components/README.md), when one exists |

## Essential Rules

- Work within the issue's scope and accepted design. Obtain explicit direction
  before expanding scope.
- Work on a dedicated issue branch, never directly on `main`, `master`, or
  another protected branch; use the GitHub conventions for branch mechanics.
- Prefer existing conventions and helper APIs. Preserve unrelated files and
  user changes unless explicitly instructed otherwise.
- Keep secrets, credentials, real `.env` values, and local runtime data out of
  commits, documentation, and tool output.
- Suggest documentation updates to maintainer when setup, architecture, decisions, workflows, schemas, or behavior changes. But seek permission to change the documentation before making changes.
- Add repo-local skills under `.agents/skills/` only for repeatable workflows
  that benefit from dedicated instructions, references, or helpers.


