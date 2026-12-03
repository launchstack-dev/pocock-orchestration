# 02 Deepen: Preflight as a script

Status: needs-triage
Category: enhancement
Blocked by: None
Strength: Strong
Parent: `.scratch/architecture-review-2026-12-03/parent.md`

## Files

- `skills/autopilot/SKILL.md:296-300`: launch **Preflight**
- `skills/autopilot/SKILL.md:327`: run **First turn** calls it with its own run id
- `skills/autopilot/SKILL.md:213-216`: build **Setup check**
- `tests/test_skills.py:1628-1636`: the test that pins the cross-seam citation

## Problem

Preflight has two callers and changes its behaviour on every branch depending on which one called it. It cites the internals of five other steps:

- build's **Setup check**;
- run's **Acceptance checks**;
- charter's **Draft** and **Create the parent issue**;
- run's **No charter yet**.

Yet almost every check in it is deterministic:

- the setup markers;
- the base fetch;
- the charter, `## Parent` and `acceptance.json` at the base ref;
- the baseline exit code;
- the guard status and the active run id.

## Solution

Add a third script, `bin/preflight BASE RUN_ID HARNESS…`, that prints each miss with its remedy and exits 0 when there are none. The prose keeps only what each caller does with a miss:

- launch applies the remedies with the user;
- run's **First turn** reports them and stops.

This follows the README's "scripts enforce what prose can't".

## Wins

- small interface, deep implementation
- testable at the script seam
- leverage: launch, run, build reuse
- caller mode switch deleted

## Before / after

```mermaid
flowchart TD
  F[run First turn] --> P[launch Preflight]
  P --> S[build Setup check]
  P --> A[run Acceptance checks]
  P --> C[charter Draft / Create the parent issue]
  P --> N[run No charter yet]
  P --> G[run-guard.sh status]
```

```mermaid
flowchart TD
  L[launch] --> X["bin/preflight: misses + remedies"]
  F[run First turn] --> X
```

## Comments
