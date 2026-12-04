# Spec: post-review fixes (run loop, triage order, skill text, run scripts)

Status: ready-for-agent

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

- `.scratch/post-review-fixes/issues/01-run-loop-fixes.md`
- `.scratch/post-review-fixes/issues/02-acceptance-runner-loose-ends.md`
- `.scratch/post-review-fixes/issues/03-triage-records-order.md`
- `.scratch/post-review-fixes/issues/04-prefactor-citation-helpers.md`
- `.scratch/post-review-fixes/issues/05-skill-text-loose-ends.md`
- `.scratch/post-review-fixes/issues/06-run-guard-loose-ends.md`

## Comments

- 2026-12-03: ticket 03 shipped early, in PR #19 (`ca91a39`). The remaining waves are 01 + 02, then 04, then 05, then 06.
- 2026-12-03, run notes for run pocock-orchestration-2026-12-03 (approved by the owner at launch):
  - Base: `autopilot/t3-routing-followups`. No charter: the no-charter path, on this spec only.
  - Route overrides for this run: builder, fixer and the builder escalation run on Claude (`claude-sonnet-5-5`, escalation `claude-opus-5-5`); small read-only tasks run on `claude-haiku-5-5`. Reason: the Codex guard block check hasn't passed.
  - Turn bound: 110.
  - Scope is this spec. Statuses on other tracker items are not this run's work.
