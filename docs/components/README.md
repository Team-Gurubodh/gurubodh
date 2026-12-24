# How-It-Works Guides

<doc_index>
Each guide explains how one implemented component works internally, so
maintainers and agents can orient themselves before changing it.
</doc_index>

Guides grow with slice work: at
[slice reconciliation](../development/workflow/verification.md#slice-reconciliation),
the agent proposes updates for each component the slice changed. A component
without a guide has not been described yet. If a guide and the code disagree,
the code is authoritative; correct the guide through the relevant issue.

## What a guide contains

- **Purpose and boundaries:** what the component owns and its handoffs to other
  components. Link the [architecture overview](../architecture.md) instead of
  repeating it.
- **Layers and main abstractions:** each with its responsibility and a link to
  its code entry point.
- **Main sequences:** the important flows through the component, with a Mermaid
  diagram whose arrows name the data crossing each boundary.
- **Failure handling and state:** which abstraction handles which errors, and
  what state persists, described as responsibilities.
- **Last updated by:** the issue and slice that last changed the guide.

## What a guide links instead of containing

| Content | Owner |
| --- | --- |
| Fields, algorithms, constants | Schemas and code |
| Setup, commands, recovery | Component guides (READMEs) |
| Rationale and tradeoffs | [ADRs](../adr/README.md) and [decisions](../decisions/README.md) |
| Cross-component obligations | [Interface contracts](../interfaces/README.md) |
| Execution history | GitHub issues |

## Guides

| Component | Guide | Last updated by |
| --- | --- | --- |
| Gurubodh CLI (proofreading path) | [How it works](gurubodh-cli.md) | #399, slice S1 |

When a guide is created, add its row here and link it from the component's row
in the [architecture overview](../architecture.md#components) and from the
component's README.
