# 01: Run loop fixes: no-charter done, held regions wait, tally on every checkpoint

Status: ready-for-agent
Blocked by: None (can start immediately)
Weight: Lite. Three bounded rules in the skill prose, each with a test.

## Parent

`.scratch/post-review-fixes/spec.md`

## What to build

A long unattended run that:
- finishes as done when it was launched on named specs with no charter and every named spec merged;
- leaves a plan held on an open human decision waiting instead of re-planning it every turn;
- keeps an accurate turn tally across a compaction.

The agent briefs on architecture-review-2026-12-03 issues 06, 07 and 08 are the contract for each behaviour. The spec's Implementation Decisions say where each rule lives.

## Acceptance criteria

- [ ] No-charter done: the completion condition's no-charter variant names "every named spec merged" as done and does not require `verdict: DONE`.
- [ ] No-charter done: run's **Stop** has the matching rule, and the charter path still requires `bin/acceptance` exit 0.
- [ ] No-charter done: a parked or waiting spec still ends the run under (b).
- [ ] Held regions: **Pick** skips a region held on an open entry until the entry is settled.
- [ ] Held regions: a settled entry makes the region takeable again, starting from the pushed plan branch.
- [ ] Held regions: a held region counts toward "no unit is takeable".
- [ ] Tally: Roles **Record** checkpoints carry the turn tally.
- [ ] Tally: **Reload state** or run's **Report** resumes the tally from the latest checkpoint.
- [ ] The docs that restate any of these rules agree (README, GLOSSARY, docs/how-it-works.md, docs/reference.md).
- [ ] `tests/test_skills.py` has one test per behaviour, each red on the base and green after.
- [ ] The full suite passes.

## Comments
