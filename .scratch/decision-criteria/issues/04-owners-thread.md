# 04: The launching thread stays the owner's thread and takes the run back up

Status: ready-for-agent
Blocked by: 03
Weight: Standard. It changes who reports a run's result to the owner.
Decisions: None

## Parent

`.scratch/decision-criteria/spec.md`

## What to build

Under T3, after launch's **Start**, the launching thread schedules a check on the run thread, reports progress, relays owner answers, and when the run stops checks its claims and reports the closing list. The run's lead stays the orchestrator. The spec's **The owner's thread** decision is the contract; quote it.

## Acceptance criteria

- [ ] A named step after launch's **Start** states the owner's thread, the scheduled check, the take-up at the stop, and that it never dispatches into a live run, as the spec words them. `T3.md` cites it.
- [ ] `GLOSSARY.md` names the owner's thread beside the orchestrator.
- [ ] Claude Code without T3 is stated as one session that is both.
- [ ] One test per rule, each shown red first.
- [ ] The report carries the restatement list and the state of each caller of **Start**, including run's resume path.
- [ ] `tests/test_skills.py` is green.
