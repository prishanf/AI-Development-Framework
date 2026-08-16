# Command: `initiative`

## Purpose

Coordinate multiple bounded AIDF changes through a canonical YAML initiative manifest
without replacing individual specs, plans, evidence, approvals, or pull requests.

## Invocation

```text
reference/scripts/aidf-initiative <initiative.yaml> validate
reference/scripts/aidf-initiative <initiative.yaml> next
reference/scripts/aidf-initiative <initiative.yaml> packet <item-id> --output packet.json
reference/scripts/aidf-initiative <initiative.yaml> conflicts <item-id> <changed-file> ...
```

## Authority and stop conditions

The command may validate and recommend; it cannot approve scope, accept risk, satisfy
CI evidence, merge, deploy, or override a human gate. It stops on unknown references,
dependency cycles, no safe ready item, forbidden-file overlap, or ambiguous ownership.

`next` considers only `ready` items whose dependencies are `closed` and returns one
deterministically ranked item. `packet` emits deterministic JSON with a SHA-256 hash.
`conflicts` fails when a changed path violates the selected item's ownership boundary.

## Output contract

Every invocation returns the result, affected files, claimed versus corroborated evidence,
risks/stop reasons, and the next action. Existing `spec`, `plan`, `build`, `validate`,
`review`, and `ship` commands remain authoritative for individual changes.
