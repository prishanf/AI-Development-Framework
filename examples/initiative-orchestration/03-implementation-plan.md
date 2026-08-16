---
type: implementation-plan
track: B
required_when: "every Track B and Track C change"
status: approved
owner: ""
created: 2026-08-13
updated: 2026-08-13
spec: examples/initiative-orchestration/01-feature-spec.md
issue: ""
branch: feat/initiative-orchestration
---

# Implementation plan: Initiative orchestration

## Goal and boundaries

Add a repository-native initiative orchestration layer covering the full proposal:
typed initiative/work-item state, dependency-aware selection, deterministic context
packets, session and conflict records, lifecycle routing, closeout validation, and
human-readable projections. Existing AIDF artifacts and human gates remain authoritative;
the first implementation will not merge, deploy, approve risk, or require a hosted service.

## Repository findings

| Area | Finding | Evidence |
|---|---|---|
| Manifest | The framework is a documentation-and-scripts repository with shell-based lint, test, and build gates. | `project.yaml` |
| Lifecycle | Existing commands define spec, plan, build, validate, review, and ship contracts. | `commands/*.md` |
| State | Project state is a compact Markdown memory document, not an execution graph. | `templates/project-state.md` |
| Schemas | Project and evidence validation already uses JSON Schema and a small Python validator. | `schemas/*.json`, `reference/scripts/lib/minischema.py` |
| Examples | `examples/sample-feature` is the canonical end-to-end artifact shape. | `examples/sample-feature/` |
| Diagrams | Lifecycle and agent orchestration diagrams are existing documentation surfaces. | `diagrams/lifecycle.md`, `diagrams/agent-orchestration.md` |
| Verification | Self-tests and consistency checks discover and validate repository contracts. | `reference/scripts/self-test.sh`, `reference/scripts/check-consistency.sh` |

## Change map

| File or area | Change | Why |
|---|---|---|
| `schemas/initiative.schema.json` | Add machine-readable initiative contract. | Fail-closed structural validation. |
| `schemas/work-item.schema.json` | Add work-item and closeout contract. | Stable bounded execution unit. |
| `reference/scripts/initiative.py` | Implement validation, next-item selection, packet generation, conflict checks, sessions, and closeout transitions. | Keep behavior vendor-neutral and testable. |
| `reference/scripts/aidf-initiative` | Add a small CLI wrapper for initiative operations. | Expose stable command surface. |
| `commands/initiative.md` | Document authority, inputs, outputs, transitions, and stop conditions. | Normative command contract. |
| `templates/initiative.yaml` | Provide the human-editable initiative template. | Make the new object discoverable and reusable. |
| `templates/work-item.yaml` | Provide bounded item and closeout template. | Standardize item records. |
| `examples/initiative-orchestration/` | Add a complete sample initiative and generated packet fixtures. | Exercise and explain the lifecycle. |
| `reference/scripts/self-test.sh` | Add initiative schema and behavior checks. | Protect the new contract. |
| `reference/scripts/check-consistency.sh` | Validate links, references, and canonical fields. | Keep documentation projections synchronized. |
| `guide/01-overview.md`, `guide/03-workflow.md`, `guide/05-documents.md`, `guide/07-commands.md` | Explain initiative layer and compatibility with change lifecycle. | Integrate the concept into framework guidance. |
| `diagrams/agent-orchestration.md`, new initiative diagram if needed | Show state and routing relationships. | Keep workflow visualization canonical. |
| `CHANGELOG.md` | Add an Unreleased entry. | Required for Track B. |

## Sequence

1. Finalize the canonical YAML representation, identifiers, lifecycle states, and hash
   rules in the spec/plan after resolving or recording the open questions.
2. Add JSON Schemas and fixture documents for valid and invalid initiatives, work items,
   dependencies, sessions, conflicts, packets, and closeouts.
3. Implement pure library functions for graph validation, deterministic ranking,
   content-addressed packet generation, conflict detection, and state transitions.
4. Add the CLI wrapper and command contract, preserving explicit human approval checks.
5. Integrate the existing command/document guidance, examples, diagrams, and changelog.
6. Add regression tests first for each acceptance criterion, including failure fixtures,
   then run the configured gates through the repository runner.

## Data and migration

No database or application persistence is changed. Initiative records are repository
artifacts, so the `database` tag does not apply. The canonical representation and its
backward-compatible optional adoption path will be documented; existing projects need
not create an initiative to use current AIDF commands.

## Verification plan

- Unit: Python tests for graph validation, ranking, packet hashing, conflicts, sessions,
  transitions, and closeout validation.
- Integration: CLI fixture tests covering create/add/ready/next/context/session/closeout.
- Static: `sh reference/scripts/check-consistency.sh`.
- Build: `sh reference/scripts/validate-manifest.sh project.yaml`.
- Test: `sh reference/scripts/self-test.sh`.
- Manual: Run the sample initiative through a blocked dependency, safe next selection,
  conflict, resume, review/remediation, and closeout sequence.

## Risks and assumptions

- Decision: YAML is the canonical authoring format; generated packets are JSON; SHA-256
  content hashes provide reproducibility and portability.
- Risk: Full proposal scope may exceed the repository's size budget; mitigate by keeping
  the implementation modular and splitting follow-up behavior into separate PRs if the
  approved scope cannot fit safely.
- Risk: Orchestration could accidentally bypass existing gates; mitigate with explicit
  authority checks and negative tests for every approval boundary.

## Completion checklist

- [ ] Scope matches approved spec.
- [ ] Tests added or updated, including pre-change-failing tests for new behavior.
- [ ] Verification commands recorded with runner evidence.
- [ ] Documentation, examples, diagrams, and changelog updated.
- [ ] Existing projects remain valid without initiative artifacts.
- [ ] PR evidence prepared and next action set to AI review after PR creation.

## Approval

- Decision: `approved`
- Approver: user
- Date: 2026-08-13
- Notes: Approved with YAML authoring, JSON packets, SHA-256 hashes, and a repository-local
  Python implementation.

## Agent instruction

For Track B and Track C changes, do not begin implementation until `Approval.decision`
is `approved`. If repository inspection contradicts the approved spec or reveals a
higher-risk track, stop and return to the spec before requesting plan approval.
