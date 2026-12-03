# 02: Setup calls `/autopilot verify`; harden and run stop refreshing the verify skill

Status: resolved
Blocked by: 01
Weight: Lite (deletes prose and one harden step; one caller line; no behavior added)

## Parent

`.scratch/verify-lifecycle/spec.md`

## What to build

The remaining callers stop restating the lifecycle. Setup step 3 (only with
`--prove`) becomes one line: run `/autopilot verify`; its commit lands in the
`chore: autopilot setup` branch. Setup step 0's `setup-pstack` note keeps
"Skip its step 7" and points at `/autopilot verify` instead of "step 3 below".
On decision 1 = b (recommended): harden step 11 is deleted; run step 2's
every-3-merged-PRs trigger runs harden for its `reflect` and `correct`
proposals only; run step 4 drops "stale verify map" from its question list. On
decision 1 = c: harden step 11 becomes "if the repo has a verify skill, run
`/autopilot verify`" and run step 2 is left alone.

## Acceptance criteria

- [ ] Setup step 3 calls `/autopilot verify` and names neither pstack verification skill.
- [ ] (decision b) Harden and run name neither `maintain-verification-skill` nor the verify map; run step 2 cites harden by name, not "step 11".
- [ ] `create-verification-skill` and `maintain-verification-skill` appear in `SKILL.md` only in the verify section; a test asserts it.
- [ ] README: quick start `harden` line and the `harden` and `setup` command rows no longer claim harden or setup refreshes or builds the skill on its own; the Proof section lists `verify` as the only owner.
- [ ] GLOSSARY.md gains **Verify skill** and **Stale** as drafted in the spec; `docs/adr/0002-*.md` records the ADR drafted in the spec.
- [ ] `python3 -m pytest -q` passes, output pasted in the PR.

## Notes for the implementer

- Candidate 6 (`named-steps`) may already have renamed step references; cite
  harden by name either way.
- On decision 1 = a, close this ticket and 01 as `wontfix` and re-plan as a
  removal.

## Comments

- 2026-12-03: owner accepted every recommended decision (A–P in the planning thread); this ticket waits only on its `Blocked by:` tickets now.
- 2026-12-03: Completed behaviours 1–3. Setup delegates to `/autopilot verify` under `--prove`, and harden and run leave refreshes to verify. The README reflects that ownership. The glossary defines Verify skill and Stale, and ADR-0002 records the decision to maintain the skill only for Prove.
- 2026-12-03: merged in PR #8 (squash b700151 on autopilot/t3-routing-followups), owner-approved with review-debt 21 for four untested rules.
