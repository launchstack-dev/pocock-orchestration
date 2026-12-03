# 05 Deepen: Ask's mode resolution as one table

Status: needs-triage
Category: enhancement
Blocked by: None
Strength: Worth exploring
Parent: `.scratch/architecture-review-2026-12-03/parent.md`

## Files

- `skills/autopilot/SKILL.md:185`: plan's **Decide**, `--auto-grill`
- `skills/autopilot/SKILL.md:198-202`: `plan --auto`
- `skills/autopilot/SKILL.md:366-367`: Ask's rules for each mode
- `skills/autopilot/SKILL.md:294`: launch accepts plain-language overrides only
- `docs/reference.md:22`: users never type `run`
- `docs/reference.md:30-34`: `--builder` and `--judge` are documented as flags on `run`

## Problem

To use Ask correctly, a caller must know:

- five things that make a session unattended;
- three charter states;
- two flags (`--auto-grill` and `plan --auto`), with different rules for a new seam.

That **interface** is about as large as Ask's **implementation**, so the module is **shallow**. On top of that, the route flags are documented on `run`, which users never type.

## Solution

1. Fold `--auto-grill` into one unattended plan mode. Its standard is the charter, or the no-charter default when there is none.
2. Resolve the Autonomy tier with one table: mode × charter state → tier.
3. Take the route flags at launch.

## Wins

- interface shrinks for every caller
- one flag to learn
- flags stop leaking run internals

## Before / after

```mermaid
flowchart LR
  C[caller] --> D[Decide: --auto-grill]
  C --> PA[plan --auto]
  C --> AM[Ask: two dense paragraphs]
  C --> RM[README / reference options]
```

```mermaid
flowchart LR
  C[caller] --> T["Ask: mode × charter → tier"]
```

## Notes

- **ADR:** ADR-0003 is unaffected. The arbiter stays one interface.
- **Subsumes:** review-debt 24's README clause about `--auto-grill`.

## Comments
