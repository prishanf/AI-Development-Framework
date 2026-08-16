---
type: feature-spec
track: B
required_when: "every Track B and Track C change"
status: approved
owner: ""
created: 2026-08-13
updated: 2026-08-13
issue: ""

classification:
  track: B
  risk: standard
  tags: [docs]
---

# Feature: Initiative orchestration

## Problem

AIDF governs individual changes well, but it has no durable object for the larger
initiative that contains those changes. Related specs, plans, branches, pull requests,
dependencies, decisions, sessions, and closeouts are disconnected. Agents and humans
therefore reconstruct context manually, can select unsafe work out of order, and cannot
reliably determine whether a milestone or initiative outcome is complete.

## Desired outcome

AIDF provides a first-class, repository-native initiative execution layer that models
milestones and bounded work items, generates reproducible context packets, recommends
exactly one safe next item, records resumable sessions and closeouts, and routes the
existing spec/build/validate/review/ship contracts without replacing human approval or
the existing evidence gates.

## Users and scenarios

- **Primary user:** Product owner or technical lead coordinating a multi-change initiative.
- **Scenario:** Given an initiative manifest with milestones and dependencies, when the
  user asks for the next item, then AIDF returns exactly one ready recommendation or a
  clear stop reason when safe selection is impossible.
- **Scenario:** Given a selected work item, when an agent starts a session, then AIDF
  creates a reproducible context packet containing only the applicable project rules,
  artifacts, decisions, risks, ownership boundaries, and verification commands.
- **Scenario:** Given parallel worktrees, when a new assignment overlaps another active
  item's ownership or dependency safety, then AIDF reports the conflict before work begins.
- **Scenario:** Given a completed work item, when the agent records closeout, then AIDF
  validates the machine-readable evidence and updates initiative and milestone state.

## In scope

- An initiative manifest with milestones, outcomes, approval gates, and durable state.
- Stable work-item records with dependencies, ownership boundaries, acceptance criteria,
  verification commands, risk tags, lifecycle status, assignment, and closeout.
- Durable decisions, assumptions, risks, blockers, approvals, evidence references, and
  artifact/prompt revisions linked to an initiative or work item.
- Dependency-aware next-item selection that returns one recommendation or a stop reason.
- Reproducible, content-addressed context packets derived from artifact revisions.
- Session start/resume/history records and conflict detection for parallel work.
- Orchestration transitions over existing AIDF lifecycle commands, including review and
  remediation routing, without autonomous merging, release approval, or risk acceptance.
- Human-readable Markdown/YAML projections and validation scripts, schemas, examples,
  command contracts, diagrams, and tests for the new contracts.

## Out of scope

- Autonomous product management, scope approval, security approval, migration approval,
  release approval, merging, deployment, or acceptance of unresolved review findings.
- A hosted service, vendor-specific integration, chat-history persistence, or mandatory
  external issue tracker integration.
- Replacing existing feature specs, implementation plans, evidence, or role contracts.
- Automatic conflict resolution or modification of files owned by another work item.

## Acceptance criteria

- [ ] A valid initiative manifest can represent milestones, work items, dependencies,
  ownership boundaries, approvals, risks, sessions, evidence, revisions, and closeouts.
- [ ] Invalid references, dependency cycles, duplicate IDs, illegal state transitions,
  and incomplete closeouts fail closed with actionable diagnostics.
- [ ] Next-item selection considers only dependency-satisfied items and returns exactly
  one recommendation, or a documented stop reason for ambiguity, risk, or no safe item.
- [ ] Context packet generation is deterministic for the same source revision and does
  not include artifacts outside the selected relevance and ownership scope.
- [ ] Parallel assignment detects overlapping allowed files, forbidden-file violations,
  dependency hazards, and stale source revisions before implementation begins.
- [ ] Session lifecycle and closeout records allow an interrupted item to be resumed
  without relying on prior chat history.
- [ ] Existing AIDF approval, evidence, review, remediation, and release gates remain
  authoritative; the orchestration layer cannot bypass them.
- [ ] Command contracts, schemas, examples, diagrams, changelog entry, and repository
  self-tests document and verify the new behavior.
- [ ] Error, empty, blocked, conflict, stale-revision, and human-approval states are
  explicitly represented and tested.

## Why this classification

This is a user-visible behavioral change to the framework's commands, schemas, lifecycle,
and durable execution records. It is standard risk because the MVP is repository-native,
reversible, and does not itself alter application data, authorization, secrets,
infrastructure, or production configuration. The `docs` tag applies because the change
must update the framework's normative contracts and examples; it does not lower the
Track B approval and evidence requirements.

## Constraints and risks

- Compatibility: Existing project manifests, feature specs, plans, evidence, and role
  commands must remain valid and usable without an initiative.
- Data/security: Initiative artifacts may contain sensitive project context; generated
  packets must honor existing AI-safety, ownership, and least-context rules.
- Performance: Selection and packet generation must remain practical for hundreds of
  work items and must avoid copying entire repositories or chat histories.
- Rollback: Remove or disable the new commands and projections; existing AIDF lifecycle
  artifacts remain the source of truth for individual changes.

## Open questions

- [ ] What exact command surface should be treated as stable for the first release?
- [x] Initiative state uses YAML as the canonical authoring representation.
- [x] Generated context packets use JSON and SHA-256 content hashes.

## Approval

- Decision: `approved`
- Approver: user
- Date: 2026-08-13
- Notes: Full proposal scope approved. YAML is canonical; generated context packets use
  JSON and SHA-256 content hashes.

## Agent instruction

Do not implement from this document until `Approval.decision` is `approved`. If an open
question changes scope or safety, stop and ask it. If implementation reveals that the
change touches schema, authorization, secrets, or production configuration, stop and
re-classify upward before continuing.
