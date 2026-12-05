# 06: The run-end retrospective counts revised rulings

Status: resolved via PR #25
Blocked by: 05
Weight: Lite. One step in run's **Stop**.
Decisions: None

## Parent

`.scratch/decision-criteria/spec.md`

## What to build

At every run's end the retrospective lists the rulings later revised and counts rulings made, revised and with no check possible. It proposes and never edits the skill. The spec's **Decision review** decision is the contract; quote it.

## Acceptance criteria

- [ ] Run's **Stop** names the decision review on the retrospective route, its revision signals, its counts and that it never edits the skill; harden runs it too.
- [ ] One test per rule, each shown red first.
- [ ] The report carries the restatement list.
- [ ] `tests/test_skills.py` is green.
