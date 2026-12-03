# 04: The routing block, CLAUDE.md and README name `/autopilot launch`

Status: resolved (merged to integration)
Blocked by: 01. It also waits on the owner's 👍 on D4 (it changes the routing line that every newly set-up repo gets).
Weight: Lite. Three lines of owner-facing text and one test.

## Parent

`.scratch/run-launch/spec.md`

## What to build

Every session that reads a routing block, and every owner who reads the README, is sent to `/autopilot launch` for an unattended run.

- **The routing-block template** in `/autopilot setup` has this long-run line: "Long unattended run (plan → build from goals) → /autopilot launch, which starts /autopilot run; fable-prompt-engine holds the prompting guidance".
- **This repo's CLAUDE.md** gets the same line in its routing block. In "Working in this repo", its list of autopilot's own rules reads "`/autopilot run` and its launch".
- **README** gets one Quick start line: `/autopilot launch    # unattended: charter, acceptance checks, then a started run`.
- **Test** (spec check 4): the template's long-run line and CLAUDE.md's are the same line, and both name `/autopilot launch`.

## Acceptance criteria

- [ ] The new test is shown red against the old text, then green.
- [ ] `grep -n "fable-prompt-engine writes" CLAUDE.md skills/autopilot/SKILL.md` prints nothing.
- [ ] Repos already set up are not edited. Their old line still works, because the engine hands off (ticket 03).
- [ ] `python3 -m pytest -q` is green.

## Comments
- 2026-12-03: owner said yes to Q–T (run-launch D1–D4). This ticket now waits only on its `Blocked by:` tickets.
