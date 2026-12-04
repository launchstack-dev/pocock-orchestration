# 04: A decision is sized again as tickets come to depend on it

Status: ready-for-human (parked after three attempts; candidate `1ddff26` on local branch `autopilot/decision-sizing-04b`; one open blocker, R3-1; waits on D18 in the spec's Comments)
Blocked by: 03 (collision: both edit `SKILL.md` and `tests/test_skills.py`; it needs only 02)
Weight: Standard. It can reopen a recorded decision in the middle of a build.

## Parent

`.scratch/decision-sizing/spec.md`

## What to build

Tickets name the decisions they depend on, the lead re-counts those dependents as work is planned, and a decision that has grown gets the larger process before more is built on it. The owner's ✗ on a `returned` decision then never costs more than the size they were shown. The spec's **Dependents are declared** and **Live sizing** decisions are the contract; quote them in the brief.

## Acceptance criteria

- [ ] Plan's **Spec and slice** step adds a `Decisions:` line to each ticket, naming the ADRs and decision-list entries it depends on, as it adds ticket weight.
- [ ] The lead re-counts dependents when tickets are written, when build's **Show the order** runs, and when a new decision cites a recorded one.
- [ ] A recorded decision is sized again at three dependents, or at two when it is recorded as `(returned)` and not yet approved.
- [ ] A decision that moves up a size gets that size's process before any further ticket that names it starts. Tickets already built are not undone by the re-size.
- [ ] A reopened decision's debate lists the answer as built among its options.
- [ ] The run's final report counts decisions per size and the number re-sized upward.
- [ ] Build's **Show the order** and `/autopilot run` are walked as callers: each one's state through the re-count is written in the report.
- [ ] One `tests/test_skills.py` test per rule above, each mutation-checked.
- [ ] The report carries the restatement list for ticket fields and for the final report's contents.
- [ ] `tests/test_skills.py` is green.
