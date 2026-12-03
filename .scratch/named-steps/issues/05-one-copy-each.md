# 05: One copy each: help defers to the routing block, the front door to build's Setup check

Status: ready-for-agent

Blocked by: 04

Weight: Lite. Deletes duplicated rows and sentences; one file is outside the repo, but none of it touches money, auth or data.

## Parent

`.scratch/named-steps/spec.md` (Q5, Q12)

**What to build:**

- **Help table.** Keep only rows that end in an autopilot subcommand, or lead into one (`/office-hours` → plan, `flows`, `fable-prompt-engine` → run, `/qa-only` → triage). Add "Change which model runs a role → `/autopilot routes`". Drop the bug, review-by-hand, ship, deploy and arena rows; the last row already sends "which skill owns a job" to the routing block. Re-key `test_qa_routed_by_hand…` to look for `/qa-only` in the routing block, and remove check 4's `xfail` mark.
- **fable-prompt-engine front door** (`~/.claude/skills/fable-prompt-engine/SKILL.md`, outside the repo and not under git). Step 1 becomes: run `/autopilot build`'s **Setup check**; if it fails, run `/autopilot setup` with the user first; the tracker is whatever `docs/agents/issue-tracker.md` names. Step 2 becomes complete sentences: run `/autopilot charter` and commit it through a PR, showing the acceptance list with each Success measure's check so the user can 👍 what done means; launch may go ahead before that PR merges when triaged specs are ready, because `run` builds them and holds planning until the charter lands. Back the file up to the scratchpad first, and append the before/after diff to this ticket's `## Comments`, since no PR records it.

- [ ] The help table has no row whose answer is a pack skill the routing block already owns, and has a `/autopilot routes` row.
- [ ] Check 4 passes without `xfail`.
- [ ] The front door no longer lists the setup check's items; its build's **Setup check** citation resolves in the suite (fable is read when installed).
- [ ] The front door's step 2 has no sentence fragment.
- [ ] `python3 -m pytest -q` is green.
- 2026-12-03, owner decision K: pstack isn't needed for now. In this ticket, make every remaining pstack step (harden's `reflect` and `correct`, `show-me-your-work`, `ketchup`) skip with a one-line note when pstack isn't installed, rather than deleting it. `test_skills.py` already skips pstack checks unless `AUTOPILOT_REQUIRE_PSTACK=1`.
