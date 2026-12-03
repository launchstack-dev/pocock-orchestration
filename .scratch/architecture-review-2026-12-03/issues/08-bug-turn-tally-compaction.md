# 08 Bug: the turn tally is lost on a mid-wave compaction

Status: needs-triage
Category: bug
Blocked by: None
Parent: `.scratch/architecture-review-2026-12-03/parent.md`
Fixed structurally by: 01

## Where

- `skills/autopilot/SKILL.md:352`: "The lead keeps a running turn tally in its wave report on the parent issue". The tally is written only at each wave.
- `skills/autopilot/SKILL.md:308`: "If not done by about <N> turns, stop under (b)."

## Failure scenario

1. A wave spans 30 turns: builder, reviews, two fixer rounds, the gate.
2. A compaction lands mid-wave.
3. The lead resumes from the last wave report's tally, which is 30 turns behind.
4. It under-counts, misses the N−3 stop, and overruns the `/goal` bound. The evaluator then sees a run that never wrote its (b) report.

The toy run's tally (7 of 40) was counted by hand across turns.

## Fix direction

Write the tally with every checkpoint, not only at wave reports. Roles' **Record** already writes a checkpoint at every dispatch and return. 01 makes the tally a field of the run state.

## Comments
