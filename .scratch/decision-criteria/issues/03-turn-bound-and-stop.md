# 03: A progressing run extends itself once, and no stop drops the guard on a live writer

Status: resolved via PR #25
Blocked by: 02
Weight: Standard. It changes when a run ends and when the guard turns off.
Decisions: None

## Parent

`.scratch/decision-criteria/spec.md`

## What to build

At N minus 3 the lead applies the spec's progress test and, if it passes, grants one extension; a second is the owner's. At every stop the guard stays on until each writer the run dispatched is confirmed stopped. The rule moves from run's **Report** to **Stop**, and the `/goal` line says so. The spec's **The turn bound** decision is the contract; quote it.

## Acceptance criteria

- [ ] Run's **Stop** holds the bound, the progress test, the extension size and cap, who grants it, units in flight, writers at every stop and the relaunch count, as the spec words them; **Report** no longer states the bound.
- [ ] Launch's **Brief** `/goal` line carries the extension clause.
- [ ] The three tests that pin the bound to **Report** move to **Stop**; none is deleted without a replacement. One test per new rule, each shown red first.
- [ ] The report carries the restatement list for the turn bound and guard-off, and the state of each caller of **Stop**.
- [ ] `tests/test_skills.py` is green.
