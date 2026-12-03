# 03 Deepen: the lead runs build; a unit is one role dispatch

Status: needs-triage
Category: enhancement
Blocked by: None
Strength: Strong
Parent: `.scratch/architecture-review-2026-12-03/parent.md`

## Files

- `skills/autopilot/SKILL.md:347`: "Brief spec builders to … follow `/autopilot build`"
- `skills/autopilot/SKILL.md:349`: "At most 3 units at once" / "The lead does not work units itself"
- `skills/autopilot/SKILL.md:389`: Roles makes the session the **orchestrator**
- `skills/autopilot/SKILL.md:224`: `implement-spec` runs every ticket on its frontier at once
- toy run, `.scratch/done-file/parent.md:23-31` in launchstack-dev/autopilot-toy-run: the lead dispatched the builder and both reviews itself, integrated and merged. It never sent a build unit.

## Problem

Run hands a builder-route subagent all of `/autopilot build`. But build needs a fresh session for each of these roles:

- the TDD worker;
- each ticket review;
- the PR review;
- the fixer;
- the arbiter.

So the subagent must orchestrate from inside the subagent. The one real run ignored this and orchestrated build from the lead.

"At most 3 units" doesn't bound the number of worktrees either, because one build unit's `implement-spec` builds its whole frontier.

## Solution

The lead runs build's per-PR pipeline itself, as the orchestrator. Each unit becomes one role dispatch. The concurrency cap counts worktrees, not units.

## Wins

- one orchestrator, matching ADR-0001
- concurrency cap becomes real
- matches the observed run
- nested dispatch question deleted

## Before / after

```mermaid
flowchart TD
  L((lead)) --> U[builder subagent]
  U --> B["/autopilot build"]
  B --> I[implement-spec: whole frontier]
  I -.can it dispatch?.-> TW[TDD worker]
  I -.-> RV[reviewers]
  I -.-> FX[fixer / arbiter]
```

```mermaid
flowchart TD
  L((lead runs build)) --> BL[builder]
  L --> TW[TDD worker]
  L --> RV[ticket and PR review]
  L --> FX[fixer]
  L --> AR[arbiter]
```

## Notes

- **ADR:** this is consistent with ADR-0001 ("one orchestrator owns the run").
- **Unverified:** I haven't checked whether a plain Claude Code native subagent can start subagents. If it can't, run's build unit can't carry out Roles under Claude Code today. Check this first; it decides how urgent this ticket is.
- **Related:** review-debt 27 items 2 and 3 (T3's PR tools, and what counts as a clean PR review). Both become the lead's job alone.

## Comments
