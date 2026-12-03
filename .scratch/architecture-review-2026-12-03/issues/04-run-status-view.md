# 04 Deepen: one status-and-closing-list definition

Status: needs-triage
Category: enhancement
Blocked by: 01
Strength: Worth exploring
Parent: `.scratch/architecture-review-2026-12-03/parent.md`

## Files

- `skills/autopilot/SKILL.md:272-276`: build's **Report**
- `skills/autopilot/SKILL.md:308`: the completion condition (the `/goal` text)
- `skills/autopilot/SKILL.md:352`: run's **Report**
- `skills/autopilot/SKILL.md:353`: run's **Stop**
- The guard-off rule is restated at `:300`, `:319`, `:327`, `:352`, `:353` and `:377`.

## Problem

The status table, the closing list and its order (human, hard stop, returned) are defined in four places. They have to match the `/goal` evaluator's text by hand. The guard-off rule is restated six times.

## Solution

Define the status table and the closing list once, as a view of 01's run-state module. The completion condition, run's **Report**, run's **Stop** and build's **Report** all cite that one definition.

## Wins

- locality: report format in one place
- three restatements fail the deletion test
- goal text can't drift

## Before / after

```mermaid
flowchart LR
  B[build Report] --- G["/goal text"] --- R[run Report] --- S[run Stop]
```

```mermaid
flowchart LR
  B[build Report] --> V["Run status: a view of Run state"]
  G["/goal text"] --> V
  R[run Report] --> V
  S[run Stop] --> V
```

## Comments
