# Spec: one launch module for an unattended run

**Status:** resolved via PR #15 and #16

Source: architecture candidate 9 (`run-launch`), planned 2026-12-03 with `/autopilot plan --auto-grill` (Pocock and gstack only, no pstack) on branch `autopilot/named-steps` (HEAD 9a00cc4, named-steps tickets 01–03 merged). It builds on the accepted specs `role-policy`, `acceptance-runner`, `hard-stops`, `ask-module` and `named-steps`, and doesn't re-plan their work.

## Problem Statement

The owner's complaint: "the fable prompt engine and loop doesn't work very well for autopilot" when they kick off a long thread that is meant to come back with fully built software. Commit e38126d fixed what "done" means (the acceptance checks). The seam between the engine and autopilot, which is how a run gets started, was never reviewed. Today:

- **Two modules own starting a run.** `fable-prompt-engine` (global, outside git, untested) has an "Autopilot front door". It copies build's **Setup check**, runs `/autopilot charter`, writes `prompts/<slug>.md` and copies autopilot's launcher template. Autopilot owns that template in run's **Launcher**, and its help row and routing line send the owner to the engine to get it.
- **The prompt file repeats the charter.** The engine's prompt file holds mission, done, authority order, flex block, pointers, run bound, reporting cadence and run constraints. In the one real example (`party-votes-app/prompts/party-votes-run.md`), every "This run" bullet is already in that repo's charter: the region order is in Wayfinder notes, deploy-ready is in Destination, the Stripe sandbox, the disk limit and the 3-unit cap are in Constraints. Reporting repeats run's **Report on the parent issue**. Mission repeats Destination. Two files say the same thing, both are read every turn, and only one goes through the attended charter PR.
- **The Fable steering has two homes.** The engine's `references/fable-5-agent-guidance.md` holds the tested drop-ins. Run's **Steering the lead** restates three of them ("keep the wording"), and the prompt file adds the flex block and the authority order. Nothing checks that the copies still match.
- **The start is Claude-only.** The launcher is a `/goal` line the owner types. Under T3 nothing starts the run thread. T3.md's **Unattended run** says "`/goal` exists only in Claude Code" and leaves a Codex lead with a stop rule but no keep-alive, although T3 has `t3_thread_launch` and `schedule_task`. The guard's coverage for each selected harness is first checked in the run's first turn, after the owner has walked away.
- **Drift can't be caught.** The engine isn't under git and has no tests. Only the named-steps citation test reads it, when it is installed.

## Solution

One **launch** module inside autopilot, `/autopilot launch` (pending owner, D1). It takes a repo from charter to a started run in four named steps:

- **Preflight:** setup, charter, acceptance list, guard.
- **Brief:** the run id and the completion condition.
- **Confirm:** one attended 👍.
- **Start:** by harness adapter.

The **Claude Code adapter** prints the `/goal` line for a Fable session. The **T3 adapter** starts the run thread itself with `t3_thread_launch` and keeps it going until the completion condition holds.

The prompt file goes (pending owner, D2):

- The charter carries the mission and the constraints.
- The completion condition carries done and the bound.
- Run's **Steering the lead** carries the authority order.
- A comment on the parent carries any notes for one run only.

The engine keeps generic prompt engineering and the Fable guidance. Its `autopilot-run` mode becomes a pointer to `/autopilot launch` (pending owner, D3). Tests catch drift across that seam.

What the owner types:

- **Claude Code:** `/autopilot launch`, then the `/goal` line it prints, in a Fable session at high effort.
- **T3:** `/autopilot launch` (`$autopilot launch` from Codex). Launch returns the run thread's link.
- **Either:** asking `fable-prompt-engine` to "set up an unattended run" still works. It hands off to launch.

## User Stories

1. As the owner, I want one command that takes my repo from "goals written" to "run started", so that I don't need to know which of two skills owns which step.
2. As the owner, I want launch to stop on a missing setup, charter, acceptance list or guard while I'm still watching, so that a run never dies on its first turn after I've left.
3. As the owner, I want launch to run `/autopilot charter` when there is no charter, so that "build this from my goals" is still one entry point.
4. As the owner, I want launch to show the acceptance runner's baseline before it starts, so that a check that can't run (exit 2) gets fixed attended.
5. As the owner, I want one confirmation that shows the run id, the parent, the turn bound, the harness, the lead's model, the guard status and the completion condition, so that I approve exactly what will run.
6. As the owner on Claude Code, I want launch to print one `/goal` line under the 4,000-character limit, so that I can paste it into a Fable session.
7. As the owner on T3, I want launch to start the run thread itself on Fable at high effort, so that I don't need a second manual step.
8. As the owner on T3, I want the link to the run thread and the command that stops it, so that I can watch the run and halt it.
9. As the owner, I want no `prompts/<slug>.md` file, so that the charter is the one place I correct the mission or the constraints.
10. As the owner, I want a note for this run only (such as "region 1 first") posted as one comment on the parent issue, so that it survives compaction without a charter PR.
11. As the owner, I want the run id chosen by launch and written into the completion condition, so that the guard's `on`/`off` and a resume all use the same id.
12. As the owner resuming after a crash, I want launch to find the active run's id and reuse it, so that the guard lets my own run resume instead of refusing it.
13. As the owner, I want launch to refuse an unattended start when a harness the routes select has no guard adapter, recommending that the role run on its Claude fallback for this run, so that a Codex builder can't run unguarded.
14. As the run lead, I want the completion condition to be the same text under both harnesses, so that "done" is judged the same way whatever started me.
15. As the run lead under T3 without `/goal`, I want something that prompts me again until the condition holds or the bound is reached, so that I don't stop early as a plain thread would.
16. As the run lead, I want the authority order (hard stops, then the charter and the acceptance list, then repo evidence, then run notes) in the run section I already re-read, so that it survives compaction.
17. As the run lead, I want the Fable steering lines in one place in what I read, so that I'm steered with the tested wording.
18. As the run lead, I want run's **First turn** to cite launch's **Preflight** instead of restating it, so that a resume checks the same things the launch did.
19. As the owner using `fable-prompt-engine` for non-autopilot prompts, I want its generic modes unchanged, so that `goal-run` and the other modes still write file-backed prompts.
20. As the owner, I want `/autopilot help` and the routing block to name `/autopilot launch` for "plan and build this unattended", so that every session routes to one owner.
21. As a maintainer, I want a test that fails when the installed engine copies the autopilot launcher or the setup check again, so that the seam can't regrow its duplicate.
22. As a maintainer, I want a test that fails when the steering lines in the run section stop matching the engine's guidance, so that the tested wording can't drift.
23. As a maintainer, I want a test that the completion-condition template exists once, in the launch section, with every placeholder, and stays under 4,000 characters filled, so that the `/goal` contract stays valid.
24. As a maintainer, I want the engine's previous text backed up before it is edited, so that an unversioned file has an undo.

## Implementation Decisions

### The module (codebase-design)

- **Module:** launch, a new section `## /autopilot launch [repo]`, attended, placed just before `## /autopilot run`. Its first line gives the reason it is autopilot's own: it is the start of `run`, and no pack starts an autopilot run.
- **Interface:** what a caller (the owner, the engine, help) must know:
  - `/autopilot launch [repo]`. Plain-language extras are accepted: a turn bound ("for 200 turns"), named specs when there is no charter yet, and run notes.
  - **Outcome:** a started run (T3), or one `/goal` line and the model to start it on (Claude Code).
  - **Error modes:** launch stops with a named remedy when **Preflight** fails. It never starts a run unconfirmed.
- **Implementation:** the four steps below. Callers don't see any of them.
  1. **Preflight** (the one definition; run's **First turn** cites it):
     - build's **Setup check**; on a miss, `/autopilot setup` with the user;
     - the charter merged on the base branch, with `## Parent` and `docs/agents/acceptance.json`, or `/autopilot charter` now;
     - the charter PR unmerged → the run may start only on triaged specs named at launch, as run's **No charter yet** says;
     - the acceptance runner on the base branch, which must not exit 2;
     - `run-guard.sh status <each harness the run's routes select>` exits 0, with no other run active.
  2. **Brief:**
     - **Run id:** repo folder name plus date, such as `party-votes-20261203`, or the active run's id when resuming.
     - **Completion condition:** filled from the one template, moved here from run's **Launcher**.
     - **Run notes,** if any: one comment on the parent.
  3. **Confirm:** one ask with the recommended answer "start". Under candidate 2's Ask it is an attended ask.
  4. **Start:** the harness adapter.
- **Seam:** the harness, as role-policy D0 named it (Claude native and T3). Launch adds a *start* operation to that existing seam, with two adapters. Two adapters make it a real seam. It is not a new seam: the T3 precedence clause and T3.md's `/goal` paragraph are where it shows today.
- **Depth:** a one-word command interface hides the setup check, charter state, acceptance baseline, guard coverage, run-id choice, condition rendering and the harness difference. Today the caller has to learn all of that, spread over two skills.
- **Leverage:** three callers (the owner, `fable-prompt-engine`, help and the routing block) and two tests learn one command.
- **Locality:** the launcher template, the preflight and the harness difference sit in one section. Changing the condition is one edit, not three files in two repos, one of them unversioned.
- **Deletion tests:**
  - **The prompt file:** delete it and nothing reappears elsewhere. Each field already lives in the charter, the run section, the condition or the parent. It is a pass-through, so delete it (D2).
  - **The engine's front door:** delete it and the job reappears in launch, its one home. It is a shallow copy, so delete it (D3).
  - **Launch itself:** delete it and the job reappears in the engine, the help row, the routing line and T3.md, as it does today. It earns its keep.

### Adapters

> 2026-12-03, superseded by what shipped in PR #16 (see SKILL.md launch's **Start** and ticket 02's Comments): no keep-alive (a launched T3 thread honours `/goal`); the thread launches idle and gets the `/goal` line only after it reads back full-access; `clientRequestId` carries the confirm time; the thread link isn't recorded on the parent. The text below is the design as specced.

**Claude Code adapter.** It prints the filled `/goal` line, and says to start a session in the repo on Fable at high effort (`/model fable`, effort high) and type it. Launch can't type a slash command itself. The `/goal` evaluator reads only the conversation, so the condition asks for surfaced runner output, tracker output and the closing list, as e38126d settled.

**T3 adapter.**

- **Thread:** `t3_thread_launch`, a new top-level thread titled `autopilot run <run id>` in the repo's T3 project, which the adapter verifies first, as T3.md's opening requires.
  - `modelSelection`: Fable 5.2 on the Claude provider at effort `high`, resolved to exact IDs through `orchestrator_capabilities` (T3.md's rule). Today that is `claudeAgent` / `claude-fable-5-2`. If it is unavailable, launch uses the orchestrator role's next authorized target and names it in **Confirm** (candidate 1).
  - `runtimeMode: full-access`, only after **Preflight**'s guard check passed. If the launching thread's own mode is lower, T3 refuses the call, and launch reports it.
  - `workspaceStrategy: root`: the lead coordinates from the project checkout, and units get their own worktrees.
  - `clientRequestId: autopilot-run-<run id>`, so a lost reply is retried safely.
- **Message:** the completion condition. If the ticket 02 spike shows a launched Claude-provider thread honours `/goal`, the message is the same `/goal` line. If not, it is the condition with "use this as your stop rule". The lead's **First turn** then creates a **keep-alive**: an interval `schedule_task` bound to its own thread (30 minutes, like `/goal`'s check-in). It prompts "continue run `<run id>` from run's **Reload state**". The lead deletes it at **Stop** or at the bound. The same applies to a Codex lead.
- **Report:** the thread link, recorded on the parent with the run id and the model. The owner watches the thread and the parent's status comments. To stop the run: interrupt the thread, then `run-guard.sh off <run id>` (candidate 3).

T3.md's **Unattended run** paragraph ("`/goal` exists only in Claude Code…") is replaced by a pointer to launch's T3 adapter.

### What moves where

| Today | After |
|---|---|
| Run's **Launcher** template | Launch's **Brief**, the only copy. Its first words become "Follow `~/.claude/skills/autopilot/SKILL.md` `/autopilot run` as run `<run id>` for `<parent issue>`…", with no "Read ./prompts/…". |
| Run intro: "launch it with the `/goal` that `fable-prompt-engine` writes" | "start it with `/autopilot launch`" |
| Run's **First turn**: setup check and charter reads | "Run launch's **Preflight**. A miss stops and reports, because fixing it is attended." The guard `on <run id>` stays (candidate 3). |
| Run's **No charter yet**: "specs … named in the prompt file" | "named in the completion condition" |
| Prompt file: authority order and flex block | Run's **Steering the lead**, one added line: hard stops, then the charter and the acceptance list, then repo evidence, then the parent's run notes. Evidence outranks them for what exists today, not for what the charter decided, and a conflict with a hard stop or a charter rule is reported, not worked around. |
| Prompt file: mission, constraints | The charter (already there) |
| Prompt file: per-run notes | One comment on the parent, read by run's **Reload state** |
| Prompt file: bound, done | The completion condition |
| Engine front door (4 steps) | Two lines in the engine: "`autopilot-run`: read and follow `/autopilot launch` in `~/.claude/skills/autopilot/SKILL.md`; this engine adds nothing to it." |
| Help row "fable-prompt-engine (writes the charter and the /goal)" | `/autopilot launch` (runs `/autopilot charter` first when there is none) |
| Routing line "fable-prompt-engine writes … the /goal; /autopilot run executes it" | "Long unattended run (plan → build from goals) → /autopilot launch, which starts /autopilot run; fable-prompt-engine holds the Fable prompting guidance" (D4) |

### Grilling record (`--auto-grill`; self-accepted unless marked pending owner)

1. **One launch module, or keep two owners?** One, in autopilot. Autopilot owns `run`, its template and its gates; the engine only copied them. **Pending owner (D1)**, because it adds a command.
2. **A new subcommand, or a last step of `/autopilot charter`?** A subcommand. The charter is revised rarely and attended, while launch happens on every run and every resume. Folding launch into charter would force a re-charter to relaunch. Part of D1.
3. **Does the prompt file survive, or fold into a charter `## This run` section?** Neither: delete it. Run notes go in one parent comment, because a charter section would need a PR for a one-run note. **Pending owner (D2)**: it changes the owner's launch artifact and the source of candidate 3's run id.
4. **Where do the Fable steering lines live?** In run's **Steering the lead**, which is what the lead re-reads. The engine's guidance reference stays their cited source, with the research behind them. A test asserts that each quoted line appears verbatim in the engine's guidance when it is installed. Self-accepted: no new seam, and one runtime home.
5. **Does launch check the guard and the adapters?** Yes, by calling candidate 3's `run-guard.sh status <harness…>` in **Preflight**. Launch doesn't register anything itself: registration stays in setup's **Packs** (once per machine, attended).
   - A missing adapter is an ask. The recommended answer runs that role on its Claude availability fallback for this run (a run override, candidate 1).
   - Until hard-stops 02 lands, **Preflight** uses setup's existing registration check.
   - Self-accepted.
6. **T3 concretely: a new thread or a scheduled task?** A new top-level thread, because the run is one long conversation. `schedule_task` is only the keep-alive, used when `/goal` isn't honoured. Not `delegate_task`: a child is tied to the launcher thread, which ends. Model: Fable 5.2 high. The owner watches through the thread link and the parent. Self-accepted inside D1.
7. **How is the turn bound set?** By a plain-language argument. The default is 100 turns `(assumed)`: nothing in the repo records a measured figure, and `/goal` resets the count on resume. No new flag. Self-accepted.
8. **Run id?** Repo folder name plus date, chosen by launch, and the active run's id on resume. It is written into the condition, so it survives compaction and resume. Self-accepted. It replaces "the launcher's prompt slug" in hard-stops 02, and nothing else about that ticket changes.
9. **Move `fable-prompt-engine` into this repo under git?** No. It is a general prompt skill used outside autopilot. After this change its only autopilot coupling is a two-line pointer, which the installed-skill tests cover. Self-accepted, recorded so the owner can overturn it.
10. **Does the engine keep the File-backed /goal rule?** Yes, unchanged, for its own `goal-run` mode. Self-accepted.

### Decision list (pending owner; planning continued on each recommendation)

- **D1: add `/autopilot launch`, one module with a Claude Code adapter and a T3 adapter?** ➡️ Yes. Two skills own starting a run today, and the T3 path has no start at all. Launch is the start of `run`, which is already autopilot's own, so the CLAUDE.md own-rules line grows by "and its launch", not by a new rule. *Alternative:* a last step, **Launch**, in `/autopilot charter`, which saves a subcommand but forces a re-charter to relaunch.
- **D2: delete the `prompts/<slug>.md` prompt file?** ➡️ Yes. Every field already lives in the charter, the run section or the condition (see party-votes, where every "This run" bullet is in the charter). Run notes go in one parent comment. The run id becomes launch's id instead of the prompt slug. Existing prompt files in other repos are left alone; an old `/goal` that reads one still works.
- **D3: edit the global `~/.claude/skills/fable-prompt-engine/SKILL.md`** (frontmatter description, the `autopilot-run` mode in its **Classify the prompt job** step, and the "Autopilot front door" section)? ➡️ Yes, with a backup to the session scratchpad first. The owner's rule forbids editing global `~/.claude/` skills from a project session without an explicit yes, and the file has no git history, so the backup is the only undo. This supersedes acceptance-runner 03 and the front-door half of named-steps 05 (see Dependencies).
- **D4: change the routing line in setup's routing-block template and in this repo's CLAUDE.md, plus the help row, to name `/autopilot launch`?** ➡️ Yes. Every session routes by that line. Repos already set up keep the old line until setup regenerates it, and it still works, because the engine hands off to launch.

## Testing Decisions

A good test here checks a contract between modules (a template exists once and fits, a caller points at the module, two copies of tested wording agree). It never checks a sentence. Prior art: `tests/test_skills.py` (`section()`, `step()`, `installed_skill()`, and the named-steps citation scan that already reads the engine when it is installed).

New or changed checks in `tests/test_skills.py`:

1. **One condition template.** The `/goal` template appears only in the launch section. It contains `<run id>`, `<parent issue>`, `<N>`, `bin/acceptance` (or `acceptance.json` until acceptance-runner 01 lands) and "tracker query". Filled with realistic values (a 60-character URL, `N` = 999), it is under 4,000 characters.
2. **No prompt file.** `prompts/` does not occur in SKILL.md or T3.md.
3. **First turn cites Preflight.** Run's **First turn** cites launch's **Preflight**. The named-steps resolver then proves the citation resolves; this test asserts only that the citation exists.
4. **Help and routing.** The help table routes to `/autopilot launch` (named-steps check 4 covers it once `launch` is in the argument hint). The routing-block template's long-run line names `/autopilot launch`, and CLAUDE.md's routing block has the same line (ticket 04).
5. **The engine hands off** (skipped when the engine isn't installed). Its SKILL.md names `/autopilot launch`, has no "Autopilot front door" heading, and doesn't contain the autopilot launcher's opening ("follow ~/.claude/skills/autopilot/SKILL.md").
6. **The steering lines match** (skipped when the engine isn't installed). Every double-quoted line under run's **Steering the lead** occurs verbatim in the engine's `references/fable-5-agent-guidance.md`.
7. **Re-keyed tests.** `test_unattended_run_has_charter_bound_and_tracker_evidence` reads the bound and the "tracker query" from the launch section, not the run section. `test_run_is_done_when_the_acceptance_checks_pass` looks for the launcher assertion in the launch section. Coordinate with acceptance-runner 01, which also rewrites it.

Each new test is shown red first against today's text, then green. To mutate a file, back it up to the scratchpad and copy it back; never use `git checkout --`.

There is no runtime script and no new bash. The launch is prose an agent follows. The end-to-end proofs are:

- **Ticket 01:** a dry run of launch in a scratchpad repo, up to the printed `/goal` line.
- **Ticket 02:** a real T3 launch of a toy run in a scratchpad repo whose one acceptance check (`test -f done.txt`) starts red, which must come back with `verdict: DONE`.

Deployed-environment boundaries: none. This is local tooling. The T3 behaviours the adapter relies on (`/goal` in a launched thread, guard hooks loaded in a T3 Claude thread, a bound schedule's delivery into a busy thread) are proven in ticket 02's spike before any prose relies on them.

## Engineering review (gstack `/plan-eng-review`, applied by the planner)

**Scope challenge.**

- **What already exists:**
  - build's **Setup check**;
  - `/autopilot charter` and its **Dry run**;
  - `bin/acceptance` (candidate 4);
  - `run-guard.sh status/on/off` (candidate 3);
  - the role routes (candidate 1);
  - run's launcher template;
  - T3's `t3_thread_launch` and `schedule_task`.

  Launch composes them and adds no new mechanism.
- **Minimum change:** one new section, the launcher moved into it, about 6 lines of run prose repointed, one T3.md paragraph replaced, the engine front door reduced to two lines, one routing line and one help row changed.
- **Files touched:**
  - SKILL.md
  - T3.md
  - test_skills.py
  - CLAUDE.md
  - README
  - the engine's SKILL.md

  That is 6 files and no new module file, under the 8-file gate. Net prose falls: the engine loses about 12 lines, the run section about 5, T3.md about 2, and launch adds about 25.

**1. Architecture.**

```text
owner ─/autopilot launch─┐        fable-prompt-engine (autopilot-run) ─points at─┐
                         ▼                                                       ▼
                 ┌───────────────── launch ─────────────────┐
                 │ Preflight: Setup check · charter+parent · │──miss──► /autopilot setup | charter (attended)
                 │   bin/acceptance <base> (≠2) ·            │──exit 2─► fix check now
                 │   run-guard.sh status <harnesses> · run?  │──adapter missing─► ask: Claude fallback this run
                 │ Brief: run id · condition · run notes→parent
                 │ Confirm (one ask)                         │
                 │ Start ──┬── Claude adapter: print /goal ──┼──► owner: Fable session, paste
                 │         └── T3 adapter: t3_thread_launch ─┼──► run thread (Fable 5.2 high, full-access)
                 └───────────────────────────────────────────┘          │ /goal, or stop rule + keep-alive
                                                                        ▼
                                  /autopilot run: First turn cites Preflight → guard on <run id> → loop → Stop → guard off
```

**Failure modes and their handling:**

- **The owner pastes `/goal` into a non-Fable session.** It runs, but with weaker steering. **Start** names the model, and **Confirm** shows it. No test is possible.
- **The T3 launch reply is lost.** The retry reuses the `clientRequestId`. Handled by the adapter.
- **Another run is active in the repo.** `status` shows it. With the same id, launch resumes it. With another id, launch stops and reports with the `off` command (candidate 3). Handled.
- **A Codex builder route has no guard adapter.** Launch asks, and the recommended answer is a Claude fallback for this run. Handled. On the owner's current routes this triggers until hard-stops 03 lands.
- **The launching thread's runtime mode is below full-access.** T3 rejects the launch, and launch reports it. Handled.
- **A T3 Claude thread may not load `~/.claude/settings.json` hooks,** so the guard could be silently off. This is the critical unknown. The ticket 02 spike proves it with a safe probe before the adapter ships. If hooks don't load, the T3 adapter stays unbuilt and launch refuses an unattended start under T3.
- **The keep-alive outlives the run.** It is deleted at **Stop** and at the bound. A run that crashes leaves it firing, and each firing re-enters **Reload state**, which finds the condition met or the guard off and deletes it. The spike checks this.

**Security.** Launch is the one place an unattended, full-access thread is started. It does so only after the guard check passed for every selected harness and after one attended confirmation. That is the blast-radius rule from the owner's CLAUDE.md, applied at the point of start.

**2. Code quality.** No new script. Launch cites the steps of setup, charter, the acceptance runner and the guard by name instead of restating them. Removing the engine's copies is the main quality gain.

**3. Tests.** The checks and the two end-to-end proofs are above. Coverage:

```text
launch section ........ [T1 template once, placeholders, <4000] [T4 help/routing]
run section ........... [T2 no prompts/] [T3 First turn cites Preflight] [T7 re-keyed launcher tests]
engine (installed) .... [T5 hands off, no front door] [T6 steering lines verbatim]
T3 adapter ............ [ticket 02 spike + toy run to verdict: DONE]  (not a pytest: needs a model run)
```

**4. Performance.** **Preflight** runs the acceptance runner once, which takes seconds to minutes. It is off the hot path.

Failure modes that are silent and have neither a test nor handling: the hooks-in-T3 case, until ticket 02's spike has run. That is why ticket 02 starts with the spike.

## Out of Scope

- The acceptance runner's mechanics (candidate 4), the guard's lifecycle, categories and Codex adapter (candidate 3), role routes and the orchestrator role (candidate 1), and the decision-list format and the Ask tiers (candidate 2). Launch calls all of these and changes none of them.
- Registering hooks or editing `~/.claude/settings.json` or the global Codex config. That stays with setup's **Packs** and hard-stops 03.
- Starting a Claude Code run headlessly (`claude -p` in the background). It breaks the owner's rule that what you start, you stop, and the owner couldn't watch it.
- Migrating existing `prompts/*.md` files in other repos.
- The engine's generic modes, references other than the pointer, and `scripts/make_heredoc.py`.
- Moving the engine into git (grilling Q9).

## Further Notes

- **Verified:**
  - In the T3 catalog on this machine, `claudeAgent` offers `claude-fable-5-2` with an `effort` option that includes `high`.
  - `t3_thread_launch` accepts `modelSelection`, `runtimeMode` (capped at the caller's mode), `workspaceStrategy` and `clientRequestId`.
  - `schedule_task` supports `interval` with `bindToCurrentThread`.
  - The run guard is registered in `~/.claude/settings.json`.
  - `python3 -m pytest -q`: 86 passed at planning time.
- **Not verified (ticket 02's spike):**
  - whether a T3 `claudeAgent` thread honours `/goal`;
  - whether it loads the user's PreToolUse hooks;
  - whether a bound interval schedule queues behind a running turn or steers it;
  - whether a Codex lead can create a schedule bound to its own thread.
- **Assumed:** a default bound of 100 turns.
- **Line references** (branch `autopilot/named-steps`, 9a00cc4): help row SKILL.md:33; routing template :90; charter :126; run :291, **First turn** :295, **No charter yet** :297, **Steering the lead** :320, **Launcher** :325–329; T3.md **Unattended run** :70–76; CLAUDE.md:51. Engine: description :3, `autopilot-run` mode :28, "Autopilot front door" :77–86, "File-backed /goal rule" :88–97.

## Glossary and ADR proposals

- **Launch:** starting an unattended run: preflight, the run brief, one confirmation, then a harness adapter starts the run lead with the completion condition. _Avoid_: kickoff, front door.
- **Completion condition:** the one text that says when a run is done (the acceptance verdict, tracker output, status table and closing list, or the turn bound). It is the `/goal` condition on Claude Code and the stop rule elsewhere. _Avoid_: launcher (that is the whole `/goal` line), goal prompt.
- **Run id:** the name launch gives a run (repo folder plus date). The guard and a resume key on it. _Avoid_: prompt slug.
- **Run notes:** instructions for one run only, posted as one comment on the run's parent issue. Anything lasting goes in the charter.
- **Keep-alive:** under a harness without `/goal`, a schedule bound to the run thread that prompts the lead again until the completion condition holds.
- No ADR. Each decision is cheap to reverse: restoring a prompt file or a front door is a revert. D1–D4 are recorded on the decision list and in the commit messages.

## Dependencies on other candidates

- **Depends on candidate 3 (`hard-stops`):** **Preflight** calls `run-guard.sh status <harness…>`, and **First turn** and **Stop** keep `on`/`off <run id>`. Hard-stops 02 says the run id is "the launcher's prompt slug". With D2 it becomes launch's run id, which is written into the condition; the guard doesn't change. Ticket 02 here is blocked by hard-stops 02. Its T3 path for Codex builders waits on hard-stops 03; until then, the recommended answer is a Claude fallback for this run.
- **Depends on candidate 4 (`acceptance-runner`):** **Preflight**'s baseline and the condition's wording use `bin/acceptance` once its ticket 01 lands, and the current prose before that.
  - Acceptance-runner 03 edits the engine's front door (lines 82 and 86), which this spec deletes. If 03 hasn't run, close it as superseded by this ticket 03. If it has, ticket 03 here deletes the edited lines anyway.
  - Both specs touch `test_run_is_done_when_the_acceptance_checks_pass`, so whichever lands second rebases it.
- **Depends on candidate 6 (`named-steps`):** citations use step names (launch's **Preflight**, run's **First turn**, **Reload state**, **Stop**), and the resolver test checks them. Named-steps 05's front-door bullet (cite the **Setup check**, fix the step 2 fragment) is superseded by ticket 03 here. Its help-table bullet stays, and ticket 01 adds the launch row on top of it. If 05 lands first, ticket 03 here replaces the section it edited. Its check 4 (every subcommand has a section and a help row) covers `launch` automatically.
- **Depends on candidate 1 (`role-policy`):** the lead's model is the orchestrator role, and the Claude fallback for a missing adapter is a run override of a route. Launch names the role and resolves nothing itself.
- **Touches candidate 2 (`ask-module`):** **Confirm** and the missing-adapter question are attended asks, and run notes sit beside the decision list on the parent. If Ask lands first, use its `ask:` call-site form.
- **No touch:** `verify-lifecycle`, `audit-route`, `cso-t3`.

## Owner decisions

None yet. D1–D4 above are open. Each ticket's `Blocked by:` line names the decisions it waits on.

## Owner decisions (2026-12-03)

The owner said yes to D1–D4 (Q–T in the planning thread): add `/autopilot launch` with Claude Code and T3 adapters, delete `prompts/<slug>.md`, edit the global fable-prompt-engine (back up first), and name launch in the routing line and help row. Build after hard-stops and acceptance-runner, which it uses, and after goal-exits 01, whose two-exit condition launch's **Brief** carries.

## Build record

| Ticket | Role | Route | Base | Dispatch | Candidate | Result |
|---|---|---|---|---|---|---|
| tests | orchestrator | session | e26d449 | direct | a8b9f68 | one guard subprocess per test (test_skills ~6.6 s -> 1 s); run policy in CLAUDE.md |
| 01 | TDD worker | claude sonnet | e26d449 | native Agent | 5d1c2b1 | 17 red as intended |
| 01 | builder | codex gpt-6.2-sol medium | 5d1c2b1 | run-launch-01-build-r1 (T3) | 025851e | merged, 312, tests/ untouched; dry run printed a 1,292-char /goal |
| 04 | orchestrator (Lite) | session | 025851e | direct, test-first | f2c0235 | routing line without "Fable" (model-name test) |
| 03 | orchestrator (Lite) | session | f2c0235 | direct, test-first | f59924e | global engine edited after backup; diff in backups/ |
| review | code-review (Standards, Spec) | claude sonnet | 0d61442 | 2 native Agents | - | 3 partials + judgement calls |
| review | orchestrator fix pass | session | 0d61442 | direct, test-first | 4eddcf6 | First turn self-id test (red on old text), authority line to spec, Keep-alive moved to 02; 314 passed |
| review | independent review | claude sonnet-5-5 | 4eddcf6 | delegate (T3) | 574eaf5 | 0 blockers, 2 should-fix (resume vs guard, no-charter unreachable), 3 nits; all fixed; 314 passed |
| review | recheck r2 | claude sonnet-5-5 | 574eaf5 | delegate (T3) | 9be9a8a | 5/5 closed or partial, 2 nits fixed; 314 passed |
| merge | merge gate | session | 9be9a8a | gh pr merge --squash --match-head-commit | 6b3b826 | PR #15 merged; ticket 02 stays open (needs owner go for a real T3 thread) |
| 02 | orchestrator (spike) | session + 2 T3 Fable threads | b394c4f | t3_thread_launch | - | /goal honoured, guard hook loads, bound schedule queues; interrupt stop ends /goal |
| 02 | orchestrator (Standard, owner asked for speed) | session | b394c4f | direct, test-first | c21b48e | T3 adapter in launch's Start; 316 passed |
| 02 | independent review | claude sonnet-5-5 | c21b48e | delegate (T3) | 55fe317 | 0 blockers, 4 should-fix, 3 nits; fixed |
| 02 | toy run | T3 Fable run thread | 55fe317 | /autopilot launch | ac140cf | private toy repo: verdict DONE in 7/40 turns; review-debt 27 filed |
| 02 | recheck r2 | claude sonnet-5-5 | ac140cf | delegate (T3) | 8aa07ba | 2 should-fix (idle launch + readback, resume), 3 nits; fixed |
| 02 | recheck r3 | claude sonnet-5-5 | 8aa07ba | delegate (T3) | 9e6408a | 3 should-fix (send id, resume search, wording); fixed without a further recheck (owner asked for speed) |
| merge | merge gate | session | 9e6408a | gh pr merge --squash --match-head-commit | 452719b | PR #16 merged |

## Comments

- 2026-12-03, triage:

> *This was generated by AI during triage.*

Resolved: shipped in PR #15 and #16 into `autopilot/t3-routing-followups`; every ticket is resolved or wontfix. The stale `ready-for-agent` line was corrected at the owner's approval.
