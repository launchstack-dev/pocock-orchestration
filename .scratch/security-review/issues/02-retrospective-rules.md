# 02: Retrospective rules from run pocock-orchestration-2026-12-03

Status: resolved via PR #22 (squash `ecc05b4`; ticket review clean at `a072fdb`)
Blocked by: 01 (collision: both edit `SKILL.md` and `tests/test_skills.py`)
Weight: Lite. Six bounded prose rules, each with a test.

## Parent

`.scratch/security-review/spec.md`

## What to build

Review-debt 29 items 1, 2, 3, 4, 7 and 8, each where the issue places it. Items 5 and 6 are in ticket 01. Quote the issue's wording; it is the contract.

## Acceptance criteria

- [x] Item 1: `CLAUDE.md` "Working in this repo" requires a rule-changing ticket or fix to return its restatement list (each sentence marked edited or standing) and the state of each caller of a step it changes; the lead rejects a report without it.
- [x] Item 2: `## Roles` **Attempts**: a fixer brief gives a reviewer's finding as evidence, never its suggested fix as permission; before a brief allows `--force`, a delete or a kill, the lead greps the module's original spec.
- [x] Item 3: build's **Build** step: a builder's or fixer's report hands reviewers no unresolved doubt; each gets a TDD-worker test or a one-line reason.
- [x] Item 4: `CLAUDE.md`: in `skills/autopilot/bin/`, every nonzero exit prints one line saying why, no `2>/dev/null` on a command whose failure sets the exit code, and each new exit path gets a test.
- [x] Item 7: the five-fixer cap counts only fixers dispatched after the PR exists; tickets keep their own three-attempt cap.
- [x] Item 8: the TDD exemption's reviewer check reads: the diff touches no source, script, config or test file.
- [x] Each rule has a `tests/test_skills.py` test that fails when the rule is deleted (mutation-checked); restatements in README, GLOSSARY and docs/ agree.
- [x] `python3 -m pytest -q` is green.
