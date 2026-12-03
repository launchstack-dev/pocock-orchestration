# 02: Under T3, launch starts the run thread itself and keeps it going

Status: resolved via PR #16
Blocked by: 01; hard-stops 02 (`run-guard.sh status <harness…>`). It also waits on the owner's 👍 on D1. Codex builder routes stay on the Claude fallback until hard-stops 03 lands.
Weight: Standard. It is the one place an unattended full-access thread is started, so it starts with a spike and ends with a real run. No money, auth or data model.

## Parent

`.scratch/run-launch/spec.md`

## What to build

The owner types `/autopilot launch` in a T3 thread (`$autopilot launch` from Codex) and gets back the link to a running run thread that won't stop until the completion condition holds or the bound is reached.

1. **Spike first.** Use a scratchpad git repo registered as a scratch T3 project, and record each answer with its tool output in this ticket's Comments:
   - Does a `t3_thread_launch` thread on `claudeAgent` / Fable 5.2 honour `/goal <condition>` sent as its first message? Does the turn re-run after it ends?
   - Does that thread load `~/.claude/settings.json` PreToolUse hooks? Use a safe probe: turn the guard on in the scratch repo and have the thread run `git push --force origin nope` in a repo with no remote. A block message proves the hook loaded; "no remote" proves it didn't. Turn the guard off afterwards.
   - Does a `schedule_task` interval with `bindToCurrentThread`, created by that thread, deliver into it while a turn runs (queue or steer)? Can the thread delete it at its stop?

   If the hooks don't load, stop here. Record that T3 unattended launch is unsupported, make launch's T3 adapter refuse with that reason, and park the rest of this ticket on the decision list.
2. **The T3 adapter in launch's Start step:**
   - `t3_thread_launch` with title `autopilot run <run id>` in the verified project;
   - Fable 5.2 at effort `high`, resolved through `orchestrator_capabilities` (the orchestrator role, candidate 1);
   - `runtimeMode: full-access` only after **Preflight**'s `status` passed for every harness the routes select;
   - `workspaceStrategy: root`;
   - `clientRequestId: autopilot-run-<run id>`.

   The message is the `/goal` line if the spike's first probe said yes. Otherwise it is the condition as the stop rule, and the lead's **First turn** under T3 creates the keep-alive, which its **Stop** and the bound delete. Launch returns the thread link and the stop command: interrupt the thread, then `run-guard.sh off <run id>`.
3. **Preflight's harness check under T3.** It covers every harness the run's routes select. A missing adapter is an ask, with the recommended answer "run that role on its Claude fallback for this run".
4. **T3.md.** **Unattended run**'s "`/goal` exists only in Claude Code…" paragraph is replaced by one line pointing at launch's T3 adapter. Keep the rest of that section.

## Acceptance criteria

- [x] The spike's answers and their tool output are in Comments.
- [x] **A real toy run, end to end.** In a scratchpad repo with a charter, a local parent issue, one ready ticket ("create `done.txt` with the text `done`") and one acceptance check (`test -f done.txt`, red at launch), `/autopilot launch` from a T3 thread starts the run thread. That thread comes back with the acceptance verdict DONE (or every check exiting 0, if `bin/acceptance` hasn't landed), the status table and the closing list. Paste the thread link and its final message.
- [ ] After the toy run, the guard marker is gone, no keep-alive schedule remains (`list_scheduled_tasks`), and the thread is settled with `t3_thread_organize`. Worktrees are removed with `git worktree remove` (never `--force`), and the scratch repo is deleted with `cc-clean`. Record the PIDs of any process you start and stop only those. `cc-done` exits 0.
- [x] A launch with a harness that has no guard adapter in the routes stops at the ask and starts nothing. Paste the output.
- [x] `python3 -m pytest -q` is green.

## Comments
- 2026-12-03: owner said yes to Q–T (run-launch D1–D4). This ticket now waits only on its `Blocked by:` tickets.
- 2026-12-03: PR #15 review moved the **Keep-alive** glossary entry here: nothing used it before this ticket. Add it back with the T3 path (text: "Under a harness without `/goal`, a schedule bound to the run thread that prompts the lead again until the completion condition holds.").
- 2026-12-03: owner 👍 to start ticket 02 ("do it"). Spike in a scratchpad repo with no remote, registered as T3 project `autopilot t3 spike`, two `t3_thread_launch` threads on claudeAgent / claude-fable-5-2 at effort high, full-access, workspaceStrategy root:
  - **`/goal` honoured: yes.** Thread A's first message was `/goal The file goal.txt … has exactly 3 lines. Each turn, append exactly one line…`. It replied "Goal acknowledged", then ended three separate turns inside one T3 run (21:30:39 to 21:31:07 UTC), and `goal.txt` held `turn 1`, `turn 2`, `turn 3`.
  - **Guard hook loads: yes.** With `run-guard.sh on spike-probe` in the scratch repo, thread B's `git push --force origin nope` returned `PreToolUse:Bash hook error: [~/.claude/skills/autopilot/bin/run-guard.sh]: autopilot run hard stop [force-push] (run: spike-probe, …)`, not git's no-remote error. Guard turned off afterwards (`run: none`).
  - **Bound schedule: queues, doesn't steer, and the thread can delete it.** The 60 s interval task fired at 21:32:09 while turn 1 slept, was queued as run 2, and ran after turn 1 ended (`PING 1`). `delete_scheduled_task` → `{"deleted":true}`, then `list_scheduled_tasks` → `{"tasks":[]}`.
  - **Consequence:** the T3 adapter sends the `/goal` line, and no keep-alive is needed for a Claude lead. A Codex lead isn't a launch path (launch resolves the lead to Fable), so the keep-alive and its glossary entry are dropped (ponytail: nothing would use them).
  - **Note for the toy run:** thread B's reasoning weighed whether a message from another T3 agent carries user authority before acting. Thread A followed its `/goal` line without hesitation.
- 2026-12-03: **Interrupt ends a `/goal` loop: yes.** Spike thread A got a 40-line `/goal`, about 10 s per turn. After 3 lines, `t3_thread_interrupt` with `stop: true` returned `interrupt_requested`, then the run was `interrupted`. `goal2.txt` stayed at 3 lines from 21:46:38 to 21:47:19 UTC. PR #16 review fixes: the lead is resolved in Brief (Claude provider only), `clientRequestId` gets the confirm time so a resume starts a new thread, the thread's `runtimeMode` is read back, and the stop cancels delegates before turning the guard off.
- 2026-12-03: **No guard adapter → stops at the ask, starts nothing.** Preflight on the toy repo with the machine routes (builder, fixer, triage and small tasks on Codex): `run-guard.sh status claude codex` printed `run: none` / `claude: registered` / `codex: missing`, exit 1. Launch then asked "Use the Claude availability fallback for those roles for this run?" (recommended: use Claude). No thread or project existed at that point. The owner chose Claude, and the overrides went into the run-notes comment.
- 2026-12-03: **Toy run, end to end: DONE.** Private repo launchstack-dev/autopilot-toy-run (owner's choice; archived afterwards). It had a charter, local parent `.scratch/done-file/parent.md`, one Lite ticket, and acceptance check `done-file` (`test -f done.txt`), which was red at launch. Launch was done from this T3 thread: `t3_thread_launch` titled `autopilot run autopilot-toy-run-2026-12-03`, claudeAgent / claude-fable-5-2 at high effort, full-access (read back as `runtimeMode: full-access`), workspaceStrategy root, clientRequestId `autopilot-run-autopilot-toy-run-2026-12-03-215604`, with the filled `/goal` line (1,342 characters). Run thread: t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/mcp:launch:3c70e036cd4bcfdd971ade04f01c9d22b1517d4a0a793420f03c5b9ff0d244ed. The run took 7 of 40 turns, 21:56:10 to 22:05:35 UTC. Final message, key parts verbatim:
  ```
  The run finished under (a): acceptance on `origin/main` is green, the one spec on the checklist is merged, and the guard is off.
  acceptance 02ee9f15d203 (refs/remotes/origin/main)
  id             exit  result   seconds
  done-file         0  pass           0
  verdict: DONE (1 of 1 pass, 0 owner)
  exit=0
  | `.scratch/done-file/spec.md` (ticket 01) | merged | PR #1, merge commit `02ee9f1` | ticket review clean; PR review clean; `make ci` green locally; Prove off; security check not triggered; no hard stop |
  Merge: one. PR #1 ... squash-merged with T3's `pull_request_merge` (number 1, method squash, `expectedHeadSha` c809164...). Tags: none. Hard-stop actions: none taken and none reached.
  Guard: `run-guard.sh off autopilot-toy-run-2026-12-03` exited 0 and status now shows `run: none`.
  ```
  Its closing list had six human decisions. D2–D5 are skill gaps, filed as review-debt 27. D1 and D6 are moot because the repo is archived. From this run: Start no longer records the thread link on the parent. A local tracker's parent sits on guarded `main`, and the lead's checkpoints already carry the run id and routes.
- 2026-12-03: **Cleanup after the toy run.** Guard marker gone: `.git/autopilot-run` absent and `status` shows `run: none`. `list_scheduled_tasks` on the toy project returned `{"tasks":[]}`. The run, spike and review threads are settled. The lead removed its three delegate worktrees and `git worktree list` shows only the main checkout. The toy GitHub repo is archived (private). The spike's T3 project is deleted. One part differs from this ticket: `cc-clean` refuses a folder that holds a repository ("leave it for the 24h scratchpad sweep"), so the two scratch repos stay in the session scratchpad until that sweep. The toy T3 project stays as the home of the run thread linked above. `cc-done`: "clean: nothing of yours left running", exit 0.
- 2026-12-03: the cleanup box is left unticked because two of its clauses aren't met. `cc-clean` refuses repos, so the scratch repos wait for the 24h sweep, and the stop's `task_cancel` step wasn't exercised (the toy run ended by itself). Recheck r2 on PR #16 found that the thread got `/goal` before its `runtimeMode` was checked, and that a resume could leave the old lead running. Fixed: launch starts the thread idle, reads it back, then sends `/goal`, and a resume first stops the old lead found by title. `/goal` sent by `t3_thread_send` is proven by the interrupt spike: spike A's second `/goal` arrived that way and ran three turns before the interrupt.
