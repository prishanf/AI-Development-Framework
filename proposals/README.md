# Proposals

Findings from installing AIDF into a real project, written up before they become
changes. Each file records what a project did, what the framework could not
express, and a recommendation — adopt, adapt, or reject.

This directory is **not vendored into a project**. It is framework development
material, like `diagrams/` and `examples/`.

A proposal is not a decision. Nothing here is part of the framework until it
lands in `guide/`, `standards/`, `commands/`, `templates/`, or `schemas/` with a
`CHANGELOG.md` entry. `CONTRIBUTING.md` still applies, in particular:

> **Prefer deleting to adding.** The most common defect in this repository has
> been volume, not absence.

Half of a good proposal's value is establishing that the framework should *not*
grow to cover the case.

| File | Source | Status |
|---|---|---|
| [2026-08-childcare-web.md](2026-08-childcare-web.md) | Installing v5.0.2 into a Nuxt 3 multi-tenant SaaS with an established `.cursor/` workflow | Open — awaiting review |
