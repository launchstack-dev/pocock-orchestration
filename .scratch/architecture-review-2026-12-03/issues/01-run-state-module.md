# 01 Deepen: one run-state module the lead reloads

Status: needs-triage
Category: enhancement
Blocked by: None
Strength: Strong
Parent: `.scratch/architecture-review-2026-12-03/parent.md`

## Files

- `skills/autopilot/SKILL.md:329-335`: four mode paragraphs (Charter merged, No charter yet, Nothing to build, Charter without `acceptance.json`)
- `skills/autopilot/SKILL.md:339`: **Reload state**
- `skills/autopilot/SKILL.md:342`: **Pick**
- `skills/autopilot/SKILL.md:352`: the turn tally, kept only in wave reports
- `skills/autopilot/SKILL.md:399`: Roles **Record**
- `skills/autopilot/T3.md:65-69`: **Retry and resume**, the only reconciliation rule
- `docs/adr/0001-delegate-planning-and-implementation.md:23`

## Problem

The run's state machine is never written down. **Reload state** rereads the charter, the acceptance list and the parent, but no **module** names:

- the units in flight and their attempts;
- the regions held on a `D<n>`;
- the run's mode;
- the turn tally.

Reconciling on resume exists only in T3.md and ADR-0001. Under Claude Code, nothing tells the lead to do it. After a compaction the lead rebuilds its state from prose spread across seven places, so there is no **locality**.

## Solution

Add one run-state module, stored on the parent. It holds:

- the run's mode;
- one row per unit, with a named state: dispatched, returned, held on `D<n>`, parked or merged;
- attempts;
- the turn tally;
- the last verdict.

Each turn loads it, reconciles it with git and the tracker, takes one transition and saves it. **Reload state**, **Pick**, **Report** and **Stop** all read from it.

## Wins

- locality: resume reads one module
- held and parked become states
- Claude Code gets resume too
- report becomes a view

## Before / after

```mermaid
flowchart LR
  L((lead after compaction)) --> R[Reload state]
  L --> M[four mode paragraphs]
  L --> P[Pick]
  L --> RC[Roles Record]
  L -.T3 only.-> T[T3 Retry and resume]
  L -.-> A[ADR-0001]
  L --> W[old wave comments]
```

```mermaid
flowchart LR
  C[Reload · Pick · Report · Stop] --> S["Run state: load, reconcile, one transition, save"]
```

## Notes

- This is the root cause of bugs 07 (held plan re-dispatched) and 08 (turn tally lost on compaction).
- It subsumes review-debt 27 item 1: where a local-markdown tracker keeps the run record when `main` is guarded. That becomes this module's storage question.
- It is consistent with ADR-0001's checkpoint and reconciliation paragraph, and lifts that paragraph out of T3.md.

## Comments
