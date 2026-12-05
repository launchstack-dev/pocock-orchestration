# 05: One copy each: help defers to the routing block, the front door to build's Setup check

Status: resolved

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

## Comments

```diff
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-SKILL.md.before-05	2026-12-03 09:02:01
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/SKILL.md	2026-12-03 09:03:53
@@ -78,8 +78,8 @@
 
 For `autopilot-run`, the engine writes no pipeline of its own. Autopilot (`~/.claude/skills/autopilot/SKILL.md`, user-only, so read and follow it) owns planning, tickets, building, gates and the run loop. The engine:
 
-1. **Checks setup,** the same way `/autopilot build` does: the repo's CLAUDE.md or AGENTS.md has an `## Agent skills` block and an `## Skill routing` block with the `<!-- autopilot` marker, and no legacy `CONTEXT.md` remains. If any of these fails, run `/autopilot setup` with the user first. The tracker is whatever `docs/agents/issue-tracker.md` names.
-2. **Runs `/autopilot charter`** and commits it through a PR. Launch can go ahead before that PR merges when there are already-triaged specs to build: `run` builds them and holds planning until the charter lands. a draft from the user's goals, feature list or wayfinder directions, a gap-only interview with recommended answers (always ask about Autonomy, and show the acceptance list with each Success measure's check so the user can 👍 what done means), and the dry run, which runs every check once. With "don't ask", it labels the assumptions and still shows the dry run.
+1. **Runs** build's **Setup check**. If it fails, run `/autopilot setup` with the user first. The tracker is whatever `docs/agents/issue-tracker.md` names.
+2. **Runs `/autopilot charter`** and commits the charter through a PR. Draft it from the user's goals, feature list or wayfinder directions. Interview the user only about gaps, offer a recommended answer to each question, and always ask about Autonomy. Show the acceptance list with each Success measure's check so the user can 👍 what done means. Run every check once in the dry run and show the results. With "don't ask", skip the interview, label the assumptions, and still show the dry run. Launch may go ahead before the PR merges when triaged specs are ready. The `run` command builds those specs and holds planning until the charter lands.
 3. **Writes a short prompt file** `./prompts/<slug>.md` covering the mission and why, a one-sentence statement of done (every acceptance check other than `owner` green on the base branch), the authority order (hard stops, then the charter and acceptance list, then repo evidence, then this prompt), the prompt flex block, pointers to the charter, the acceptance list and the parent issue, the run bound, the reporting cadence and any run-specific constraints. Loop and gate rules live in autopilot and the charter; don't restate them.
 4. **Emits the launcher** from autopilot's `/autopilot run` section, with the turn bound and paths filled in. For `<parent issue>`, use the charter's `## Parent` link, which `/autopilot charter` creates before launch. Tell the user to start the session on Fable at high effort; the run turns on autopilot's run guard itself.
 
```

- 2026-12-03: Help points to the routing block and lists `/autopilot routes`. The fable front door uses build's Setup check and spells out charter approval and launch timing. Owner decision K makes pstack optional in setup and gives each skipped pstack step a one-line report entry.
- 2026-12-03: merged in PR #7 (squash 255b3ea on autopilot/t3-routing-followups) after a clean independent recheck at 57da10a.
- 2026-12-03: its front-door parts are superseded by run-launch 03, which deleted the engine's "Autopilot front door" section.
