# 07 Bug: a plan held on a human decision can be re-dispatched every turn

Status: needs-triage
Category: bug
Blocked by: None
Parent: `.scratch/architecture-review-2026-12-03/parent.md`
Fixed structurally by: 01

## Where

- `skills/autopilot/SKILL.md:207`: plan's **End**. `plan --auto` holds `to-spec` and ends with only the decision list.
- `skills/autopilot/SKILL.md:342`: **Pick**. "a region of the destination with no spec → `plan --auto`", with no exception for a region waiting on a `D<n>`.
- `skills/autopilot/SKILL.md:180`: plan runs in one context, so a fresh plan unit starts grilling from scratch.

## Failure scenario

1. `plan --auto` on region R hits a human-tier question. It posts D3 and ends with no spec.
2. On the next turn R still "has no spec", so **Pick** sends `plan --auto` again.
3. The new planner re-grills, reaches the same open D3 and ends again.

This repeats until the turn bound. Ask's human tier says "its branch … waits", but **Pick** never consults it.

## Fix direction

Add one line to **Pick**: skip a region whose `plan/<slug>` branch exists with an open entry that it waits on. 01 makes this a named state.

## Comments
