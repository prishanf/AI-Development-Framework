# Field findings — childcare-web, v5.0.2 install

**Date:** 2026-08-12
**Source project:** a Nuxt 3 / Drizzle / Better-Auth multi-tenant SaaS, ~360 merged PRs,
with an established agent workflow of its own: 15 Cursor rules, 18 Cursor commands,
2 skills, and a PR-review GitHub Action.
**How these were found:** installing AIDF 5.0.2 into it and reading what the framework
could *not* express about a workflow that already worked.

The install itself was clean — `aidf-install.sh` wrote 30-odd paths, overwrote nothing
project-owned, and the manifest validator correctly failed on four unfilled fields.
Nothing below is an install defect. Every item is a place where the project had a real
answer and the framework had no slot for it.

Recommendations are stated per item. Four are worth adopting, two are worth adapting
narrowly, two should be rejected — the framework does not need to grow to cover them.

---

## 1. Contract fragments (shared includes) — **adopt**

**What the project has.** `.cursor/commands/_pr-parse.md`, a ten-line fragment that
resolves a PR reference from a URL, a bare number, `git remote`, or `GITHUB_OWNER`/
`GITHUB_REPO`. Five commands say "parse the PR reference per `_pr-parse.md`" instead
of restating it. The leading underscore marks it as not directly invocable.

**What AIDF lacks.** The eight contracts in `commands/` each restate their own context
loading, output contract, and authority limits. `guide/07-commands.md` defines the
five-part output contract once, but every contract repeats it in its own words — which
is precisely the drift `CONTRIBUTING.md` warns about ("a new rule is stated in exactly
one file; others link to it").

**Recommendation.** Add `commands/_shared/` with fragments for the parts that are
genuinely identical across contracts (output contract, context-loading order, authority
limits, evidence-reporting rules), and have each contract link to them. The naming
convention — leading `_`, not invocable — should be stated in `adapters/README.md`, so
`aidf-install.sh` knows not to generate a slash command for it.

**Change surface.** `commands/_shared/*.md` (new), the eight contracts (link, delete
restated prose), `adapters/README.md`, `reference/scripts/aidf-install.sh` (skip `_*`),
`reference/scripts/check-consistency.sh` (fragments are vendored, links stay closed).

**Version impact.** Minor. Contracts get shorter, not different.

---

## 2. A `fix` contract — Track A's missing fast path — **adopt**

**What the project has.** `bug-fix.md` and `bug-fix-review-only.md`: report → GitHub
issue labelled bug → `issue-<n>-<slug>` branch → fix → commit → PR → review comment →
stop. By commit volume this is the project's most-used workflow.

**What AIDF lacks.** The framework says a Track A change "has exactly one document: its
pull request", and then ships no command that produces one. Every path into the codebase
runs through `spec` → `plan` → `build`, all three of which are written for Track B/C.
An agent handed "this button is broken on Safari" has to either over-process it or work
outside the framework. In this project, it worked outside the framework — which is the
result the framework should care about.

**Recommendation.** Add `commands/fix.md` as a ninth contract, explicitly Track A only,
with a hard stop: the moment the fix requires a behavior decision, a schema change, or
any Track C tag, it escalates to `spec` rather than continuing. That escalation clause is
the whole design — without it, `fix` becomes a way to route Track B work around the spec
gate, and the framework is worse off than with no `fix` at all.

**Change surface.** `commands/fix.md` (new), `guide/07-commands.md` (command table),
`guide/02-tracks.md` (Track A now names its command), `guide/03-workflow.md`,
`diagrams/lifecycle.md`, `adapters/README.md`.

**Version impact.** Minor if `fix` is additive; the portable core stays five commands.

**Open question for review.** Is `fix` part of the portable core an adapter must expose,
or an operational extension alongside `design`/`validate`/`preview`? Recommend
extension — a surface with no issue tracker cannot honour the issue step.

---

## 3. The last mile: git and host mechanics — **adapt, narrowly**

**What the project has.** `commit-push.md`, `pr-merge.md`, `pr-review-fix.md`,
`create-release.md`, and four Node scripts (`pr-review.mjs`, `pr-merge.mjs`,
`post-pr-review.mjs`, `create-release.mjs`) that actually call the GitHub API.

**What AIDF lacks.** `ship.md` prepares release documents and stops. `review.md` says
findings are "published on the host" without saying how. The gap between "the framework
says publish" and "something publishes" is filled per project, differently each time.

**Recommendation.** Do **not** put git or `gh` commands in the contracts — that breaks
the vendor-neutrality rule and would make `ship.md` GitHub-specific. Instead extend
`reference/` , which already exists for exactly this ("a reference, not the contract"):
add `reference/scripts/` helpers for PR creation, review publication, and release
tagging, driven by manifest fields, and have the contracts reference them as one
possible runner. `reference/github/` already sets the precedent.

**Change surface.** `reference/scripts/` (new helpers), `standards/evidence.md` (what a
host-published review must contain to count as evidence), `commands/review.md` and
`commands/ship.md` (point at the reference implementation).

**Version impact.** Minor.

---

## 4. A skills / expertise layer — **adopt**

**What the project has.** `.cursor/skills/nuxtjs/SKILL.md` and
`.cursor/skills/playwright/SKILL.md` — stack expertise (idioms, performance patterns,
directory conventions) with `name` and `description` front matter, loaded on relevance
rather than always.

**What AIDF lacks.** Four slots — `commands/` (what to do), `standards/` (what must be
true), `templates/` (what to write), `schemas/` (what validates) — and no slot for *how
this stack works*. Projects put it in always-on rules instead, which is the wrong place
for it (see item 5).

**Recommendation.** Do not ship stack skills — the framework must stay stack-neutral.
Do define the slot: a documented `skills/` convention a project fills in, with front
matter (`name`, `description`, `applies_to`), a statement that skills are *knowledge,
never authority* (a skill can never relax a gate or grant permission a contract
withholds), and adapter mapping in `adapters/README.md` for surfaces that support them
natively. `templates/conventions.md` is the closest existing thing and should link to it.

**Change surface.** `adapters/README.md`, `guide/05-documents.md`,
`templates/conventions.md`, possibly `templates/skill.md` (new).

**Version impact.** Minor.

---

## 5. Path-scoped standards — **adopt**

**What the project has.** Cursor rules carry `globs:` and `alwaysApply:`. The RBAC rule
applies to `server/api/**` and `app/pages/**`; the admin-styling rule applies to
`app/pages/admin/**/*.vue`.

**What AIDF lacks.** `standards/` is fourteen documents of all-or-nothing prose. There is
no way to say "the database standard is what matters when you are in `server/database/`".

**Why this matters more than it looks.** `guide/07-commands.md` is emphatic that context
is a budget and that a model given fifty files reasons worse about the three that
matter. The framework then hands every agent fourteen unscoped standards. In this
project, the same tension had already produced a concrete failure: eight rules marked
`alwaysApply: true`, ~1,300 lines, loaded on every single request regardless of task.
The framework's advice and the framework's own shape disagree.

**Recommendation.** Add optional front matter to each `standards/*.md` — `applies_to:`
(path globs) and `always:` (bool) — and state in `guide/07-commands.md` that the
context-loading order is filtered by the paths in the plan's change map. This is
additive: a standard with no front matter keeps today's behavior.

**Change surface.** All fourteen `standards/*.md` (front matter),
`guide/07-commands.md`, `standards/manifest.md`, `check-consistency.sh` (validate the
globs resolve).

**Version impact.** Minor, additive.

---

## 6. Generated documents — **adopt, small**

**What the project has.** `scripts/generate-rbac-doc.ts` produces
`docs/01-Architecture/12a-RBAC_MATRIX.generated.md` from the permission source. The
`.generated.md` suffix tells every reader and agent not to hand-edit it.

**What AIDF lacks.** `guide/05-documents.md` treats every document as hand-authored with
`type`/`status`/`owner` front matter. A generated document has no meaningful owner, and
an agent that "updates" one silently loses the change on the next regeneration — a
failure mode the framework currently has nothing to say about.

**Recommendation.** One paragraph in `guide/05-documents.md`: the `.generated.md`
convention, front matter carrying `generated_by` instead of `owner`, and a rule that
agents never edit them — they change the generator and re-run it. Optionally a
`documents.generated: []` manifest list so a gate can check they are current.

**Change surface.** `guide/05-documents.md`, optionally `templates/project.yaml` +
`schemas/project.schema.json`.

**Version impact.** Patch or minor.

---

## 7. Project-defined gates — **reject as specified, revisit narrowly**

**What the project has.** `scripts/check-date-patterns.mjs` (enforces the UTC storage
rule) and `scripts/check-page-auth.ts` (every page declares auth), plus a 540-line rule
and a 242-line rule stating the same requirements in prose.

**The tempting change.** Add `gates.custom: []` to the manifest so projects can register
arbitrary scripts as gates.

**Why to reject it.** "Five gates, not ten" is load-bearing, and `CONTRIBUTING.md` lists
gate structure as a major-version concern. An open-ended custom-gate list makes the gate
count unbounded and per-project, which defeats the point of a portable contract — an
agent could no longer know what "gates passed" means without reading each project's
list. It also has a working answer today: these are lint rules, and `commands.lint`
already exists. `yarn lint && node scripts/check-date-patterns.mjs` satisfies the lint
gate with the project's own checks inside it.

**What is genuinely missing** is smaller: nothing in `standards/quality-gates.md` says
that a project *may* compose extra checks into a required command, or that doing so is
the supported way to enforce project-specific invariants. Two sentences, no schema
change.

**Change surface.** `standards/quality-gates.md`.

**Version impact.** Patch.

---

## 8. State-document rotation — **reject**

**What the project has.** `docs/Work-History/progress-and-accomplishments-N.md`, 23 files
and counting, rotated at 10 entries by `scripts/progress-rotate.mjs`, with a rule
requiring an update after every completed request.

**Why it is worth naming anyway.** It is a real answer to a real problem — a
`project-state.md` that only ever grows — and it is the kind of practice a project adds
because the framework left a question open.

**Why to reject it.** It duplicates the implementation record. AIDF is explicit:
*the implementation record is the pull request — writing a second narrative of the same
change produces two sources of truth and one of them will be wrong.* Twenty-three
progress files is that second narrative, at scale. `project-state.md` answers "what is
true right now" and is meant to be rewritten, not appended to; if it is growing without
bound, the fix is to rewrite it, not to rotate it.

**What to do instead.** Add one sentence to `templates/project-state.md` making the
rewrite-don't-append expectation explicit, since this project read the absence of that
sentence as permission to append. That is the whole finding.

**Change surface.** `templates/project-state.md`.

**Version impact.** Patch.

---

## Summary

| # | Finding | Recommendation | Impact |
|---|---|---|---|
| 1 | Contract fragments / shared includes | Adopt — `commands/_shared/` | Minor |
| 2 | A `fix` contract for Track A | Adopt — with a hard escalation clause | Minor |
| 3 | Git and host mechanics | Adapt — into `reference/`, never the contracts | Minor |
| 4 | Skills / expertise layer | Adopt the slot, ship no stack skills | Minor |
| 5 | Path-scoped standards | Adopt — optional `applies_to:` front matter | Minor |
| 6 | Generated documents | Adopt — `.generated.md` convention | Patch |
| 7 | Project-defined gates | Reject the schema change; document composing into `lint` | Patch |
| 8 | State-document rotation | Reject; state the rewrite expectation instead | Patch |

Items 1, 5, and 6 make the framework smaller or sharper. Item 2 closes a real hole. Items
7 and 8 are cases where the project's answer is worse than the framework's, and the fix is
to say what the framework already meant.

Nothing here is implemented. Each adopted item needs its own change, its own gate run,
and its own `CHANGELOG.md` entry.
