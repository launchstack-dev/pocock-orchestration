# Spec: post-review fixes (run loop, triage order, skill text, run scripts)

Status: resolved via PR #21

Source: `/autopilot triage` on 2026-12-03, regrouped the same day at the owner's request. The first triage split this work into three specs by theme (run-loop-fixes, skill-hygiene, script-hardening). They share `SKILL.md` and its tests and need an order, and order between specs is invisible to build and run. This spec replaces all three, so `to-tickets` edges and build's collision rule carry the order.

Each ticket's source issue is the contract for its behaviour:
- architecture-review-2026-12-03 issues 06, 07 and 08;
- review-debt 18, 19, 20, 21, 23, 25 and 26, plus 27 item 4;
- the owner's request that triage establish order and parallelism.

The owner accepted review-debt 25's proposal and 26's four "keep" recommendations.

## Problem Statement

An owner starting long unattended runs hits four sets of gaps.

1. **The run loop.**
   - A no-charter run can't finish as done.
   - A plan held on a decision is re-planned every turn.
   - The turn tally is lost on compaction.
2. **Triage.** It groups issues without recording build order or showing what can run in parallel.
3. **Skill text.** Earlier reviews deferred five gaps.
4. **The two run scripts.**
   - The run guard: same-day run ids collide, an unreadable marker has no remedy, and `on` isn't atomic.
   - The acceptance runner: output is unbounded, a second signal skips the SIGKILL, a failed worktree add leaves an empty directory, and submodule checkouts land in the wrong place.

## Solution

One spec, six tickets, one PR. The edges and build's collision rule decide the order:

| Wave | Tickets | Why |
|---|---|---|
| 1 | 01 run-loop fixes · 02 acceptance runner | They share no files, so they run in parallel. 01 is first among the `SKILL.md` tickets because it fixes live bugs. |
| 2 | 03 triage records order | Shares `SKILL.md` with 01 (collision). |
| 3 | 04 prefactor the citation test helpers | Shares `tests/test_skills.py` with 01 and 03 (collision). |
| 4 | 05 skill-text loose ends | Blocked by 04: its tests use the new helpers. |
| 5 | 06 run guard | Edits launch's text in `SKILL.md` (collision). |

## User Stories

1. As an owner who launched on named specs without a charter, I want the run to report done when every named spec merged.
2. As that owner, I want a parked or waiting spec to still end the run under (b).
3. As an owner away from a run, I want a plan held on my decision to wait, not be re-planned every turn.
4. As that owner, I want my reply to free the held region, with the next plan starting from the pushed plan branch.
5. As an owner of a long run, I want the turn tally to survive a compaction, so that the run stops near its bound.
6. As an owner triaging a backlog, I want triage to put dependent or file-sharing issues in one spec, so that their order is enforced.
7. As that owner, I want to see the waves before I approve the grouping, so that I know what runs in parallel.
8. As an owner launching several named specs, I want them to be independent by construction, so that building them in parallel is safe.
9. As a maintainer, I want the citation test to check citations rather than restate them.
10. As an owner without pstack, I want `--prove`, `/autopilot verify` and `harden` to say they need pstack.
11. As a reader of flows, I want the glossary's term "verify skill".
12. As a maintainer, I want the four verify-lifecycle rules pinned by tests.
13. As an owner, I want a `/cso` run with a named helper failure treated as partial, never clean.
14. As a run lead, I want a ticket that adds no code to skip the TDD worker, with its acceptance command failing at the base as red-first evidence.
15. As an owner launching twice in one day, I want distinct run ids.
16. As an owner whose guard marker is unreadable, I want the block message to name a remedy.
17. As an owner, I want `on` to be atomic.
18. As an owner running acceptance checks, I want bounded output, a SIGKILL that survives a second signal, no empty directory after a failed worktree add, and correct submodule checkouts.

## Implementation Decisions

- **Run loop (01).**
  - On the no-charter path, done means every named spec is merged. Launch's **Brief** fills a no-charter variant of the completion condition that keeps the status table, closing list, checklist and actions-taken requirements, and drops the verdict requirement.
  - Run's **Stop** and **No charter yet** carry the matching rule. The charter path is unchanged.
  - **Pick** skips a region with a pushed `plan/<slug>` branch and an open entry it waits on, until the entry is settled.
  - Roles **Record** checkpoints carry the turn tally, and **Reload state** resumes it from the latest checkpoint.
- **Triage (03).**
  - Group by dependency and shared files, never by theme. One group becomes one spec with edges.
  - Separate groups must be independent.
  - Triage prints the waves before approval. No cross-spec edge mechanism is added: independence makes one unnecessary.
- **Citation helpers (04).** The resolver and the no-bare-numbers ban replace the hard-coded pair list. One citation regex serves every citation test.
- **Skill text (05).**
  - Each pstack-only path cites the skip rule's exception, and the README agrees.
  - flows says "verify skill", and the ban test scans flows.
  - Four verify-lifecycle tests are added.
  - In build's **Security**, a report or log that names a helper failure counts as **partial**. Reporting the quirk upstream to gstack is the owner's job.
  - The TDD exemption covers only tickets that add no code, and the build report says when it was used.
- **Run guard (06).**
  - The run id is the repo folder name plus the launch time to the minute. A resume still reuses the active id.
  - The block message keeps the `off` command.
  - `on` creates the marker atomically (`ln` or `set -C`).
  - An unreadable marker's block message names a remedy.
  - Trim the script where trimming costs no check.
- **Acceptance runner (02).**
  - Output is bounded with `RLIMIT_FSIZE` and a tail read of the last ~64 KB.
  - A second signal still ends in SIGKILL.
  - A failed `git worktree add` leaves nothing behind.
  - The checkout root is correct in a submodule.
  - The interface stays the same: arguments, exit codes and the verdict line.
- **Accepted as they are** (owner, at triage), per review-debt 26 items 1–4:
  - node resolution climbing into the main checkout;
  - checkouts kept when a check writes untracked files;
  - the list judged by the commit that edits it;
  - environment passthrough.
- **Machine rule.** `run-guard.sh` and `bin/acceptance` kill processes or remove worktrees, so each gets a `/cso` and an `/adhd` review of its file before merge. Findings are fixed in this PR or listed for the owner.
- **Citations.** Steps are cited by name. Grep README, GLOSSARY and docs/ for restatements of every changed rule before pushing.

## Testing Decisions

- Prose behaviours (01, 03, 05) are tested through `tests/test_skills.py`. Each gets a test that fails when its rule is deleted. Back the file up to the scratchpad for the mutation check; never `git checkout --`. Expected strings are lowercase.
- The scripts (02, 06) are tested through `tests/test_acceptance.py` and `tests/test_run_guard.py`. These take about 20 s each, so run them only when a script changes. Where a fix can't be tested on this platform (signal timing), the PR says what was checked by hand.
- Prior art for prose tests: `test_preflight_guard_check_lets_the_runs_own_first_turn_through` and `test_launch_start_has_a_t3_adapter_that_starts_the_run_thread`.
- Set `TMPDIR` outside any checkout, because the run guard is live. The full suite runs once before the push.
- There is no deployed environment.

## Out of Scope

- Architecture-review 01–05, review-debt 22 and 24, and 27 items 1–3: the `/autopilot plan` session covers them.
- A cross-spec edge mechanism.
- Removing the `off` line from the block message.
- Moving acceptance checkouts out of `.claude/worktrees/`.
- Requiring a charter to launch.

## Tickets

- [x] `.scratch/post-review-fixes/issues/01-run-loop-fixes.md`: merged in PR #21
- [x] `.scratch/post-review-fixes/issues/02-acceptance-runner-loose-ends.md`: merged in PR #21
- [x] `.scratch/post-review-fixes/issues/03-triage-records-order.md`: merged in PR #19
- [x] `.scratch/post-review-fixes/issues/04-prefactor-citation-helpers.md`: merged in PR #21
- [x] `.scratch/post-review-fixes/issues/05-skill-text-loose-ends.md`: merged in PR #21
- [x] `.scratch/post-review-fixes/issues/06-run-guard-loose-ends.md`: merged in PR #21

## Comments

- 2026-12-03: ticket 03 shipped early, in PR #19 (`ca91a39`). The remaining waves are 01 + 02, then 04, then 05, then 06.
- 2026-12-03, run notes for run pocock-orchestration-2026-12-03 (approved by the owner at launch):
  - Base: `autopilot/t3-routing-followups`. No charter: the no-charter path, on this spec only.
  - Route overrides for this run: builder, fixer and the builder escalation run on Claude (`claude-sonnet-5-5`, escalation `claude-opus-5-5`); small read-only tasks run on `claude-haiku-5-5`. Reason: the Codex guard block check hasn't passed.
  - Turn bound: 110.
  - Scope is this spec. Statuses on other tracker items are not this run's work.
- 2026-12-03, run pocock-orchestration-2026-12-03 checkpoints (lead: T3, claudeAgent `claude-fable-5-2` effort=high). Latest turn tally is on the last line of this list.
  - First turn: guard on (started 2026-12-04T00:41:57Z). Preflight passed: setup check, base `8107d01` = origin, guard status exit 0, no other run. No charter, so the no-charter path. `bin/acceptance refs/remotes/origin/autopilot/t3-routing-followups` → `verdict: ERROR fatal: path 'docs/agents/acceptance.json' does not exist in '8107d01…'`, exit 2 (expected without a charter).
  - Routes (exact T3 ids, harness-default options): builder and fixer claudeAgent `claude-sonnet-5-5` (run override), attempt 3 `claude-opus-5-5` (run override); TDD worker `claude-sonnet-5-5`; independent code review `claude-sonnet-5-5`; heavy-review, arbiter, planner `claude-opus-5-5`; small read-only `claude-haiku-5-5` (run override); retrospective `claude-sonnet-5-5`.
  - Integration branch `autopilot/post-review-fixes`, cut from `8107d01`. Waves: 01 + 02, then 04, then 05, then 06.
  - Wave 1 dispatch: ticket 01, builder, attempt 1, base `8107d01`, clientRequestId `prf-1203-01-build-a1`. Ticket 02, builder, attempt 1, base `8107d01`, clientRequestId `prf-1203-02-build-a1`.
  - Ticket 01 returned: candidate `389bf5e` on `autopilot/post-review-fixes-01` (base `8107d01`), worktree `~/.t3/worktrees/pocock-orchestration/t3-e27f204a-8a912c69c8e9dc84`, builder's full suite `321 passed in 47.72s`. Ticket review dispatched: independent code review, claudeAgent `claude-sonnet-5-5`, clientRequestId `prf-1203-01-review-r1`. Turn tally: 3.
  - Ticket 02 returned: candidate `14af792` on `autopilot/post-review-fixes-02` (base `8107d01`), worktree `~/.t3/worktrees/pocock-orchestration/t3-23abdb49-79ea27fbafd76bd8`, builder's full suite `322 passed in 52.65s`. Dispatched on independent code review, claudeAgent `claude-sonnet-5-5`: ticket review `prf-1203-02-review-r1`, `/cso` `prf-1203-02-cso-r1`, `/adhd` `prf-1203-02-adhd-r1`. Leftover for the owner: a TDD worker's hand-check repo at `/private/var/folders/8p/9rh8gmt51k136wy79xj_9r240000gn/T/tmp.BLcum5qkxN` (112K; `cc-clean` refuses it). Turn tally: 5.
  - Ticket 01 review r1 on `389bf5e`: **not clean** (attempt 1 failed). B1: a no-charter run is still sent through `bin/acceptance` by **Acceptance checks**, **Reload state** and **Charter without `acceptance.json`**, which ends "don't claim done". B2: Brief's instruction for editing the `/goal` template is ambiguous. Reviewer's test line at the candidate: `225 passed in 2.44s`. Builder worktree removed (clean). Fixer dispatched: ticket 01, fixer, attempt 2, claudeAgent `claude-sonnet-5-5`, base `389bf5e`, clientRequestId `prf-1203-01-fix-a2`. Turn tally: 6.
  - Outage: all four running delegates (`prf-1203-01-fix-a2`, `prf-1203-02-review-r1`, `prf-1203-02-cso-r1`, `prf-1203-02-adhd-r1`) failed with `API Error: Can't reach the API server (ENOTFOUND)`. An availability failure, so no attempt is counted. All four confirmed terminated; their worktrees were clean (no partial edits) and are removed, with the two finished ones. Network back. Relaunched on the same routes with clientRequestIds `prf-1203-01-fix-a2b`, `prf-1203-02-review-r1b`, `prf-1203-02-cso-r1b`, `prf-1203-02-adhd-r1b`. Turn tally: 9.
  - Ticket 01 fixer returned (attempt 2): candidate `2c435ad` on `autopilot/post-review-fixes-01` (on `389bf5e`), `tests/test_skills.py` `226 passed in 1.30s`, new TDD-worker test `test_no_charter_run_never_runs_acceptance_or_waits_for_a_list`. Fixer worktree removed (clean). Recheck dispatched: independent code review, claudeAgent `claude-sonnet-5-5`, clientRequestId `prf-1203-01-review-r2`. Turn tally: 11.
  - Ticket 02 `/cso` (`prf-1203-02-cso-r1b`) on `14af792`, base `8107d01`: **partial**, run `1796346934672-ff9671711496d8a1`. First status line `Repository Git metadata identity changed during snapshot capture` (SNAPSHOT_RACE, retried once). The helper's search worker failed twice (`INVALID_SCHEMA: Search worker failed`). No supported findings. Three hypotheses (`gstack-cso inspect 1796346934672-ff9671711496d8a1`): `9866fdb7…` low `acceptance:52` (signal during `git worktree add` leaves a directory and a partial registration), `dca0fb3e…` low `acceptance:14` (group signal after the leader is reaped), `603de7f9…` informational `acceptance:41` (deeply nested list JSON raises `RecursionError`, exit 1 without a verdict line). Turn tally: 12.
  - Ticket 01 recheck r2 on `2c435ad`: **clean** (B1, B2 and the nits closed; reviewer's line `226 passed in 1.61s`). Integrated: `autopilot/post-review-fixes` fast-forwarded `8107d01` → `2c435ad` by host command (no merger delegate needed for a fast-forward). Nits carried to the PR review's fix pass or the owner: `T3.md:73` first sentence unscoped ("With a charter,"); **Stop**'s "no unit is takeable" has no no-charter clause and the closing list's `owner` checks have no source there; the new test's **Reload state** assertion only checks for the string "no merged charter"; the `/goal` line is frozen at launch if a charter lands mid-run.
  - Wave 2 dispatch: ticket 04, builder, attempt 1, claudeAgent `claude-sonnet-5-5`, base `2c435ad`, clientRequestId `prf-1203-04-build-a1`. Test-only ticket: no TDD worker (there is no code for a second author to make pass); its mutation checks are the red-first evidence. Turn tally: 13.
  - Ticket 04 returned: candidate `c688229` on `autopilot/post-review-fixes-04` (base `2c435ad`), `tests/test_skills.py` +4/−42, `225 passed in 1.17s` (one test removed: `test_step_references_use_names`). Builder worktree removed (clean). Ticket review dispatched: independent code review, claudeAgent `claude-sonnet-5-5`, clientRequestId `prf-1203-04-review-r1`. Turn tally: 14.
  - Ticket 02 `/adhd` (`prf-1203-02-adhd-r1b`) on `14af792`: **not clean** (attempt 1 failed). Four regressions the diff added, each reproduced: (1) `acceptance:53-54`, a `git worktree add` that fails after populating the directory (failing post-checkout hook) leaves the checkout and its registration, and `os.rmdir` masks git's error; (2) `acceptance:52-55`, a signal during the add skips all cleanup; (3) `acceptance:54`, when git removes the directory itself `os.rmdir` raises and the intended message never prints; (4) `acceptance:25,74`, a hard `RLIMIT_FSIZE` below 1 GiB makes `setrlimit` raise in the child, a traceback and exit 1 with no verdict line. For the owner (pre-existing): 5 orphaned checks and a leftover checkout after SIGKILL of the runner; 6 a signal during `git worktree remove` leaves a half-deleted checkout and prints two verdicts; 7 processes that leave the check's group survive; 8 small signal windows around the grace period; 9 unbounded waits; 10 the 1 GiB cap is per file and inherited; 11 a check can pass without checking anything. Waiting on the ticket's code review to batch one fixer round. Turn tally: 15.
  - Ticket 02 code review r1 (`prf-1203-02-review-r1b`) on `14af792`: **not clean**. Blocking: the failed-add regression (same as `/adhd` 1; reproduced with a failing post-checkout hook). Non-blocking, fix in the same commit: the low-hard-limit crash (same as `/adhd` 4); the tail read has no test (hand check: 20 MB peak RSS with the seek, 1.7 GB and 138 s without); the first TERM sits before the `try`; a bare repo now errors where the base ran; the raised line cap should equal the final line count. Rulings: the 1 GiB cap satisfies the criterion; SIGTERM and SIGHUP are covered as well as SIGINT; submodule root correct. Reviewer's line `37 passed in 27.06s` (`tests/test_acceptance.py`). Reviewer worktrees removed (clean). Fixer dispatched: ticket 02, fixer, attempt 2, claudeAgent `claude-sonnet-5-5`, base `14af792`, clientRequestId `prf-1203-02-fix-a2`. Turn tally: 16.
  - Ticket 04 review r1 on `c688229`: **clean** (mutation checks rerun by the reviewer on `SKILL.md`, `T3.md` and `README.md`; reviewer's line `225 passed in 3.73s`). Integrated: `autopilot/post-review-fixes` fast-forwarded `2c435ad` → `c688229` by host command. Nits carried: `check_citations` docstring overstates (pack citations are skipped when the pack isn't installed); `step` docstring incomplete; the scanned-files tuple is repeated in three places.
  - Wave 3 dispatch: ticket 05, builder, attempt 1, claudeAgent `claude-sonnet-5-5`, base `c688229`, clientRequestId `prf-1203-05-build-a1`. Turn tally: 17.
  - Ticket 05 returned: candidate `19ece34` on `autopilot/post-review-fixes-05` (base `c688229`), 5 files +114/−18, `tests/test_skills.py` `237 passed in 2.14s`, twelve new tests by TDD workers. Builder worktree removed (clean). Ticket review dispatched: independent code review, claudeAgent `claude-sonnet-5-5`, clientRequestId `prf-1203-05-review-r1`. Turn tally: 19.
  - Ticket 02 fixer returned (attempt 2): candidate `7b02465` on `autopilot/post-review-fixes-02` (on `14af792`), 3 files +109/−9, script 81 lines, `tests/test_acceptance.py` `44 passed in 47.48s`, fixer's full suite `329 passed in 57.13s`. F1–F7 fixed; F5 has no test. Fixer worktree removed (clean). Recheck dispatched: independent code review, claudeAgent `claude-sonnet-5-5`, clientRequestId `prf-1203-02-review-r2`. `/adhd` is not rerun on the 17-line fix: the recheck reproduces each `/adhd` case and reviews the new force-remove path, and `/cso` runs again on the PR head. Turn tally: 21.
  - Ticket 05 review r1 on `19ece34`: **not clean** (attempt 1 failed). Blocking 1: `docs/how-it-works.md:35` still says autopilot skips each `/pstack:` step and only "`--prove` needs it". Blocking 2: the exception's tail "or drop the flag" is wrong for `verify` and `harden`, and run's **Pick** now sends a pstack-less run into harden's stop. Thirteen deletion mutations were each caught; two contradicting-sentence probes passed (substring-only assertions). Reviewer's line `237 passed in 2.63s`. Reviewer worktree removed (clean). Fixer dispatched: ticket 05, fixer, attempt 2, claudeAgent `claude-sonnet-5-5`, base `19ece34`, clientRequestId `prf-1203-05-fix-a2`. Decisions D1 and D2 posted below. Turn tally: 22.

**D1 · human** · waits: nothing
Ticket 05 makes `/autopilot harden` stop without pstack. Run's **Pick** calls harden's **Reflect and correct** after every three merged PRs: should a run without pstack skip that call and note it in the report, as it did before this spec?
➡️ Yes, skip and note: pstack is optional and the run is unattended. The PR is built this way because it keeps the base's behaviour; a ✗ changes one clause in **Pick**.
Reply 👍 to accept, or write your answer.

- Run checkpoints, continued:
  - Ticket 02 recheck r2 on `7b02465`: **not clean** (attempt 2 failed). F1–F7 and both test gaps closed and reproduced, but B1: the new handler runs `git worktree remove --force` and `shutil.rmtree`, against the acceptance-runner spec's A4 ("without `--force`… The runner never deletes files itself") and review-debt 26's "Keep A4". The lead's fixer brief wrongly allowed the force-remove; the lesson is saved to memory. Fix keeps A4 (no owner decision needed): plain `git worktree remove`, the existing "Kept" path for a dirty interrupted checkout. Reviewer's line `44 passed in 34.96s`. Reviewer worktree removed (clean). Fixer dispatched: ticket 02, fixer, attempt 3 on the escalation route, claudeAgent `claude-opus-5-5`, base `7b02465`, clientRequestId `prf-1203-02-fix-a3`. If attempt 3 fails, the ticket parks. Turn tally: 23.
  - Ticket 05 fixer returned (attempt 2): candidate `80645bd` on `autopilot/post-review-fixes-05` (on `19ece34`), 5 files +39/−11, `tests/test_skills.py` `241 passed in 0.95s`, four new tests and two tightened by a TDD worker. Fixer worktree removed (clean). Recheck dispatched: independent code review, claudeAgent `claude-sonnet-5-5`, clientRequestId `prf-1203-05-review-r2`. Turn tally: 24.
  - Ticket 05 recheck r2 on `80645bd`: **clean** (B1, B2 and the nits closed; both probes now red; reviewer's line `241 passed in 4.19s`). Integrated: `autopilot/post-review-fixes` fast-forwarded `c688229` → `80645bd` by host command. Nits carried: two tests still miss a contradicting sentence added on its own line; "(or the helper that failed)" and `T3.md`'s helper-failure clause have no failing-on-delete test; the **Pick** test checks three words only; setup with `--prove` and no pstack does not say whether setup itself stops.
  - Wave 4 dispatch: ticket 06, builder, attempt 1, claudeAgent `claude-sonnet-5-5`, base `80645bd`, clientRequestId `prf-1203-06-build-a1`. Turn tally: 26.
  - Ticket 02 fixer attempt 3 (escalation route, `claude-opus-5-5`, clientRequestId `prf-1203-02-fix-a3`) returned candidate `189651c` on `autopilot/post-review-fixes-02`: no `--force`, no delete (grep of the script for `force|rmtree|unlink|os.remove` is empty), the add is back inside the single `try`, 80 lines; fixer's line `331 passed in 39.10s`. Its worktree is removed. Recheck r3 dispatched: independent code review, claudeAgent `claude-sonnet-5-5`, clientRequestId `prf-1203-02-review-r3`. Not clean parks ticket 02. Turn tally: 28.
  - Ticket 02 recheck r3 on `189651c`: **clean** (reviewer's line for `tests/test_acceptance.py`: `46 passed in 44.42s`; force-remove, dropped-rmdir and second-signal mutations each fail a test; three failed-add cases reproduced by hand, each exit 2, "nothing kept", empty root). Integrated by merge commit `7d930b0` on `autopilot/post-review-fixes` (lead worktree `.claude/worktrees/prf-integration`, `docs/reference.md` auto-merged). Reviewer's worktree removed. Nits carried: the "Kept" paragraph names the wrong cause and fix after an interrupted add (the real fix is `git worktree unlock <path>`); `os.rmdir` of the runner's own empty temp directory is inside A4's letter and listed for the owner; script is 80 lines against A1's "Target ≤ 70"; a linked worktree of a submodule is not covered; the 1 GiB cap also applies to files a check writes. Turn tally: 30.
  - Ticket 06 builder (clientRequestId `prf-1203-06-build-a1`) returned commit `ea99a19`, merged with the integration tip as candidate `0e546c6` on `autopilot/post-review-fixes-06`: `on` creates the marker with `ln` of a fully written temp file; an unreadable marker's block message ends with `rm -r <marker>` for the owner; run id is `<folder>-YYYY-MM-DD-HHMM` in UTC, stated in launch's **Brief**; script 108 → 110 lines; builder's lines `70 passed in 19.77s` (`tests/test_run_guard.py`) and `345 passed in 47.30s` (full suite, before the merge with 02). The installed guard's status line was unchanged before and after. Its worktree is removed.
  - Ticket 06 reviews dispatched on `0e546c6` against base `7d930b0`, all claudeAgent `claude-sonnet-5-5`: independent code review `prf-1203-06-review-r1`, `/cso` `prf-1203-06-cso-r1`, `/adhd` `prf-1203-06-adhd-r1`. Turn tally: 32.
  - Ticket 06 `/cso` on `0e546c6` (base `7d930b0`): **partial**. Run ID `1796350386513-67cef65c368a9967`; no supported findings; the helper's `search` failed three times with `INVALID_SCHEMA` "Search worker failed" (the same helper failure as the ticket 02 run), so the repo-wide searches for other callers and for credential patterns did not run; `run-guard.sh`, its tests and the prose changes were read in full. First `start` refused with `SNAPSHOT_RACE`; the second ran. Hypotheses, non-blocking: `ln … 2>/dev/null` hides why `on` failed (silent exit 1); two launches in one UTC minute share a run id, so the second `on` is treated as a resume; pre-existing, outside the diff: one gap in the guarded patterns (kept in the private report). Lead's read-only look at the installed helper (gstack 1.103.2.0): the compiled `gstack-cso-core` embeds the worker as `search-worker.js` while the code asks for `./search-worker.ts`, so the failure looks like a packaging fault that a rerun will not clear. Turn tally: 34.
  - Ticket 06 `/adhd` on `0e546c6`: **clean** (nothing blocks the diff; 12-way race in a scratch repo gave exactly one winner; the installed guard's status line unchanged). Added by the diff, non-blocking: (1) the printed `rm -r <marker>` has no ownership check, so a stale copy pasted later removes a healthy marker; (2) `ln … 2>/dev/null` plus a bare `exit` makes a non-race failure exit 1 with no output; (3) the loser's recursion calls bare `"$0"`, which is exit 127 when the script was started by bare name. Pre-existing, for the owner: seven items. Four are ways a guarded command can pass while a run is active; they stay in the reviewer's thread and the run's final message, not here, because this repo is public. The other three: `off <id>` from another repo exits 0 silently; a marker with no trailing newline reads as unreadable; `registered` only regex-tests the settings file. Turn tally: 35.
  - Ticket 06 review r1 on `0e546c6`: **not clean**, one blocker: `run-guard.sh:88-90`, when `ln` fails and no marker exists, `on` exits 1 with nothing printed (repro: a failing `ln` shim on `PATH`). Everything else holds: 150 race rounds with 0 bad at the candidate against 149 of 150 double winners at the base; block message, `status` and `off` byte-identical to the base; reviewer's line `312 passed in 34.33s` (`tests/test_run_guard.py tests/test_skills.py`). Ruled as owner items: 110 lines against "about 50–60"; two launches in one minute share an id. All three reviewers' worktrees removed.
  - Ticket 06 fixer, attempt 2 (same route, claudeAgent `claude-sonnet-5-5`), clientRequestId `prf-1203-06-fix-a2`, from `0e546c6`: `on` prints a reason and exits 1 when it cannot create the marker; bare `"$0"` fixed only if free. Left for the owner by the lead's decision: the `rm -r` remedy stays unguarded (a guarded form would strand a marker with no trailing newline). This is the PR's fifth fixer run (01, 02 twice, 05, 06), so the next review failure parks. Turn tally: 37.
  - Ticket 06 fixer returned candidate `c55285b` on `autopilot/post-review-fixes-06` (2 script lines, 52 added test lines, no existing test edited): a failed create with no marker now prints `Cannot create the run marker <path>: the guard is not on.` and exits 1; the loser re-runs through `bash "$0"`; script still 110 lines; fixer's full-suite line on this tree (tickets 01, 02, 04, 05, 06 together): `361 passed in 65.59s (0:01:05)`. Its worktree is removed. Recheck r2 dispatched: independent code review, claudeAgent `claude-sonnet-5-5`, clientRequestId `prf-1203-06-review-r2`. Turn tally: 39.
  - Ticket 06 recheck r2 on `c55285b`: **clean** (blocker closed; 81-line scenario set byte-identical to `0e546c6` after normalising; 50 race rounds with one winner each; both mutations fail their tests; reviewer's line `73 passed in 19.68s` for `tests/test_run_guard.py`). Nits carried: `bash` is looked up on `PATH` for the re-run; a redundant half in one new assertion. Integrated: `autopilot/post-review-fixes` fast-forwarded `7d930b0` → `c55285b`.
  - Full suite at the integration head `c55285b`, run by the lead before the push: `361 passed in 60.65s (0:01:00)`, exit 0. Pushed `autopilot/post-review-fixes` and opened **draft PR #21** (https://github.com/orloworks/pocock-orchestration/pull/21) against `autopilot/t3-routing-followups`; merge-base `8107d01`; GitHub reports it mergeable; no GitHub CI run started. The base tip on origin moved to `643b210` during the run (another session's tracker-only commit; none of the PR's files).
  - PR-level dispatch on head `c55285b`, both claudeAgent `claude-sonnet-5-5`: PR review `prf-1203-pr21-review-r1` (Pocock `code-review` against the PR base, posted with `gh pr review`); `/cso` at the head `prf-1203-pr21-cso-r1` (the machine rule's check on both scripts' final text; build's **Security** trigger itself is not met: no Heavy ticket, and the diff touches no auth, payments, email or secrets). Turn tally: 41.
  - PR #21 review on head `c55285b`: **clean**, posted at https://github.com/orloworks/pocock-orchestration/pull/21#pullrequestreview-6182224592 (reviewer's line `242 passed in 2.13s` for `tests/test_skills.py`; cites the lead's full-suite line for the rest). No contradiction between tickets 01, 05 and 06 in launch's **Brief** or the run section; every restatement agrees; no citation by number; stories 1–5 and 10–18 and every ticket criterion met apart from the `/cso` and `/adhd` ones; no hard-stop file in the diff. Nits carried: `tests/test_acceptance.py:217-231` parses the runner's source; the no-charter test passes when "no `verdict: DONE` is required" is negated; **Brief**'s no-charter variant keeps "merged, parked or waiting"; **Stop**'s closing list assumes `owner` checks exist; **Preflight** has no branch for an unreadable marker; the `cap_output` shortcut comment names no upgrade condition. Turn tally: 43.
  - `/cso` at PR #21's head `c55285b` (base `8107d01`): **not clean: partial, with four supported findings.** Run ID `1796351697645-fb9421daabac1388`; first status `"status":"running","completeness":"not assessed"`, then `finished` / `partial`. The helper's `search` failed again (`INVALID_SCHEMA` "Search worker failed"). Both scripts and both script test files were read in full. `bin/acceptance`: no supported finding. `run-guard.sh`: four supported findings, all in the guarded-pattern table and its matching loop, which this PR does not change (entry D3). Hypotheses, non-blocking: one on where the hook finds the marker, one on a runner killed with SIGKILL. **PR #21 is parked** on D3; the merge gate's other lines hold (every ticket review clean, PR review clean, full suite green at the head). Turn tally: 45.

**D2 · human** · waits: nothing
The TDD exemption "covers only tickets that add no code" (the spec's wording), and the reviewer of an exempt ticket checks "that its diff adds no code". Should "adds no code" be defined as: the diff touches no source, script, config or test file?
➡️ Yes: a reviewer can then check it from the diff's file list. Not built: the PR carries the spec's wording unchanged.
Reply 👍 to accept, or write your answer.

**D3 · human** · waits: PR #21 (tickets 01, 02, 04, 05 and 06)
`/cso` at PR #21's head `c55285b` is not clean, so the PR is parked. It is partial (the helper's `search` failed with `INVALID_SCHEMA` "Search worker failed"), and it has four supported findings, all in `run-guard.sh`'s guarded-pattern table and its matching loop. This PR does not change that table, ticket 06 says the guarded categories stay unchanged, and the gaps are already live on the base. Merge PR #21 as it is and fix the four findings in their own ticket, or hold the PR until they are fixed?
- `3f5d0a2e49ff2469ad161a1e4a3d8ce2` · medium · `skills/autopilot/bin/run-guard.sh:108`
- `c70084726d4b80b9af592a0df6dff3c7` · medium · `skills/autopilot/bin/run-guard.sh:7`
- `097275be615b96ae21900abce1a7a0cb` · low · `skills/autopilot/bin/run-guard.sh:11`
- `2c90b703bf6b82fe8239122753fcc78f` · low · `skills/autopilot/bin/run-guard.sh:5`
- Detail and `/cso`'s repair for each: `gstack-cso inspect 1796351697645-fb9421daabac1388`.
➡️ Merge as it is, then send the four findings to `/autopilot triage` as one run-guard ticket: the PR makes none of them worse, every ticket review and the PR review are clean, and the suite is green at the head (`361 passed in 60.65s`). The merge command is `gh pr ready 21 && gh pr merge 21 --squash --match-head-commit c55285b60f075014bc4d0c17d731249c1afab19c`; no fixer is left for this PR (five used).
Reply 👍 to accept, or write your answer.

**D4 · human** · waits: any `/cso` run reporting complete on this machine
The `/cso` helper's `search` command failed in all three runs today (`INVALID_SCHEMA` "Search worker failed"), so every run ends partial. In the installed gstack 1.103.2.0 the compiled `gstack-cso-core` embeds the worker as `search-worker.js` while the code asks for `./search-worker.ts` (read from the binary, not confirmed by a repro). Upgrade or rebuild gstack and report the fault upstream?
➡️ Yes: run `/gstack-upgrade`, then rerun `/cso` on PR #21's head once `gstack-cso search` works. It changes a global install, so the run did not do it.
Reply 👍 to accept, or write your answer.

**D5 · human** · waits: nothing
The run's retrospective (fresh delegate, clientRequestId `prf-1203-retro`) proposes six rule changes, ranked by rounds saved in this run. Send them to `/autopilot triage`?
1. `CLAUDE.md`: a ticket or fix that changes a rule returns the list of every sentence that restates or cites it (edited or standing) and the state of each caller of a changed step; the lead rejects a report without it. (01 and 05 each lost a round to a missed restatement.)
2. `## Roles`, **Attempts**: a fixer brief gives a reviewer's finding as evidence, never its suggested fix as permission; before a brief allows `--force`, a delete or a kill, the lead greps the module's original spec. (02 lost a round and its escalation to the lead's brief.)
3. Build's **Build** step: a builder's report may not hand reviewers a doubt; each doubt gets a TDD-worker test or a one-line reason first. (06's blocker was flagged by its own builder.)
4. `CLAUDE.md`: in `skills/autopilot/bin/`, every nonzero exit prints one line saying why, and each new exit path gets a test.
5. Build's **Security**: run `/cso` once per PR at the head; a spec's machine rule naming a file is met by that run; `/adhd` stays per ticket; retry `start` once on `SNAPSHOT_RACE`.
6. Build's **Security**: "keep the attack scenario private" also covers `/adhd` and review findings about a guard or runner script, in every place the lead writes.
Also for a ruling: does a fixer dispatched before the PR exists count toward "5 fixer runs per PR"? The run counted all five; the retrospective recommends counting only fixers dispatched after the PR exists.
➡️ Yes to all six, and count only post-PR fixers: each traces to a round or a slip this run paid for, and tickets already have their own three-attempt cap.
Reply 👍 to accept, or write your answer.

**Final status, run `pocock-orchestration-2026-12-03`** (stopped under (b) at turn tally 47 of 110: no unit is takeable, the spec's one PR waits on D3)

| Ticket | State | Evidence |
|---|---|---|
| 01 run-loop fixes | built, in PR #21, parked on D3 | ticket review clean at `2c435ad` after one fix round |
| 02 acceptance runner | built, in PR #21, parked on D3 | ticket review clean at `189651c` after two fix rounds (attempt 3 on the escalation route); `/adhd` at `14af792`, findings fixed |
| 03 triage records order | merged earlier in PR #19 | not this run's work |
| 04 citation helpers | built, in PR #21, parked on D3 | ticket review clean at `c688229`, first time |
| 05 skill-text loose ends | built, in PR #21, parked on D3 | ticket review clean at `80645bd` after one fix round |
| 06 run guard | built, in PR #21, parked on D3 | ticket review clean at `c55285b` after one fix round; `/adhd` clean at `0e546c6` |

Merge gate for PR #21 at head `c55285b`: ticket reviews clean (5 of 5); PR review clean; full suite green (`361 passed in 60.65s (0:01:00)`); `/cso` **not clean** (partial, four supported findings in `run-guard.sh`, none in `bin/acceptance`). Prove was off (no `--prove`). Nothing was merged or tagged, and no hard-stop action was taken. `bin/acceptance` has no list to run (no charter). Open entries: D1, D2 (wait on nothing), D3 (waits: PR #21), D4, D5. The guard is turned off at this stop.

**After the run, 2026-12-03: the owner replied "yes on all" to D1–D5 in the session.**

- Settled D1: yes. A run without pstack skips harden's **Reflect and correct** and notes it; PR #21 is built that way.
- Settled D2: yes. "Adds no code" means the diff touches no source, script, config or test file. Not built yet: review-debt 29, item 8.
- Settled D3: yes, merge as it is. PR #21 was marked ready and squash-merged at head `c55285b` as `5155da1` on `autopilot/t3-routing-followups` (T3 `pull_request_merge`, squash, expected head `c55285b60f075014bc4d0c17d731249c1afab19c`). The table above is superseded: tickets 01, 02, 04, 05 and 06 are merged. The four `/cso` findings and the `/adhd` items are filed as review-debt 28.
- D4: the owner replied yes, and it was **not applied**. Checking the upgrade first showed that gstack removed `/cso` upstream (commit `2fae1d78`, 2026-11-25), so `/gstack-upgrade` would delete the skill this repo's **Security** step and test suite name instead of fixing its search. gstack stays at 1.103.2.0. Replaced by review-debt 30, which needs the owner's choice.
- Settled D5: yes to all six, and only fixers dispatched after the PR exists count toward the cap. Filed as review-debt 29.
