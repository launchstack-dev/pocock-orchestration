# 01: Every review opens with a status line, and the merge gate reads it

Status: resolved via PR #25
Blocked by: None (can start immediately)
Weight: Standard. It changes what the merge gate accepts as a clean review.
Decisions: None

## Parent

`.scratch/decision-criteria/spec.md`

## What to build

A ticket review and a PR review each open with one line naming the head and base they read and a status of CLEAN, FINDINGS or NOT ASSESSED. The merge gate merges only on CLEAN for the current head. The spec's **Review status** decision is the contract; quote it in the brief.

## Acceptance criteria

- [ ] Roles' **Review** states the line `Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`, what a blocking finding must cite, that anything else is a nit, and what each status means, as the spec words them.
- [ ] The merge gate requires CLEAN for the current head on every ticket review and the PR review; FINDINGS and NOT ASSESSED do not merge. Build's **Independent review** and Roles' **Attempts** use the status, not the word "clean".
- [ ] `T3.md`'s review dispatch asks for the line as the first line of the result.
- [ ] `GLOSSARY.md` defines blocking finding and nit; `docs/how-it-works.md` and `README.md` say the same as the skill.
- [ ] One `tests/test_skills.py` test per rule, each shown red first.
- [ ] The report carries the restatement list for "clean" across `skills/`, `README.md`, `GLOSSARY.md` and `docs/`, and the state of each caller of the merge gate.
- [ ] `tests/test_skills.py` is green.
