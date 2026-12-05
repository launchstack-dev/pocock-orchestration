# 03: With no charter, unattended questions are sized, not parked

Status: resolved via PR #23 (squash `e605be5` on `autopilot/t3-routing-followups`, 2026-12-04)
Blocked by: 02
Weight: Standard. It removes the rule that sends every no-charter question to the owner.

## Parent

`.scratch/decision-sizing/spec.md`

## What to build

A run in a repo with no charter sizes and settles its questions the same way a chartered run does, using the default gate list, so it no longer parks on its first design question. The spec's **No charter** decision is the contract; quote it in the brief. It is blocked by 02 so that a Large question in such a run meets the debate, not the owner.

## Acceptance criteria

- [ ] The rule "with no charter, every unattended question outside `--auto-grill` is `human`" is gone from Ask. In its place: sizing applies with the default gate list.
- [ ] `--auto-grill`'s rules stand unchanged: a new seam goes to the human, and with no charter so does a proposal to delete an owner-facing command or flag or to contradict an ADR or the repo's `CLAUDE.md`.
- [ ] With no charter, the seam check and the slicing approval follow their sizes too, so a no-charter plan reaches its tickets without an owner reply.
- [ ] The charter template's default `human` line names secrets and auth beside what it lists today.
- [ ] gstack's spawned-mode rule for a session with no charter is checked against the new default and its sentence is edited or marked standing.
- [ ] `/autopilot run`'s and launch's no-charter paths are walked as callers: each one's state through Ask is written in the report.
- [ ] The existing test for the no-charter default is replaced by one for the new rule, not deleted; each new or changed rule has a mutation-checked `tests/test_skills.py` test.
- [ ] The report carries the restatement list for the no-charter default across `skills/`, `README.md`, `GLOSSARY.md` and `docs/`.
- [ ] `tests/test_skills.py` is green.
