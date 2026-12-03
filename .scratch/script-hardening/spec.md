# Spec: run guard and acceptance runner loose ends

Status: ready-for-agent

Source: `/autopilot triage` on 2026-12-03 of review-debt 25 (run guard) and the smaller fixes in review-debt 26 (`bin/acceptance`). Those issues' bodies are the contract. The owner approved the grouping (one spec, two tickets, one PR) and accepted review-debt 25's proposal and 26's four "keep" recommendations. Build after `.scratch/skill-hygiene/` merges.

## Problem Statement

Code reviews deferred edge cases in the two scripts that enforce a run:

- **Same-day run ids.** Two runs in one repo on one day share a run id, so a fresh launch reads as a resume.
- **Unreadable guard marker.** It blocks every guarded command and prints no remedy.
- **Racing `on` calls.** Two concurrent `on` calls can both succeed.
- **Unbounded runner output.** The acceptance runner's output has no size limit.
- **Second signal.** A second signal during the grace period skips the SIGKILL.
- **Failed worktree add.** It leaves an empty directory and reports it as kept.
- **Submodules.** Run from a submodule, the checkout lands under `.git/modules/`.

## Solution

Fix each edge case in its script, keep both scripts' interfaces the same, and run `/cso` and `/adhd` on each script before merge.

## User Stories

1. As an owner launching twice in one day, I want each launch to get its own run id, so that the second run isn't mistaken for a resume and the first run's `off` doesn't unguard it.
2. As an owner whose guard marker is unreadable, I want the block message to say how to clear it, so that I'm not stuck.
3. As an owner, I want `on` to be atomic, so that two concurrent launches can't both arm the guard.
4. As a maintainer, I want the guard trimmed toward its spec's size where trimming costs no check.
5. As an owner running acceptance checks, I want bounded output, so that a chatty check can't fill the disk.
6. As an owner, I want a second signal to still end in SIGKILL, so that no check outlives the runner.
7. As an owner, I want a failed worktree add to leave nothing behind, so that "Kept" means something.
8. As an owner in a submodule, I want the checkout root in the right place.

## Implementation Decisions

- **Run id.** The run id is the repo folder name plus the launch time to the minute. Update launch's **Brief**, run's example, GLOSSARY's **Run id** and the docs. A resume still reuses the active run's id.
- **Block message.** It keeps the exact `off` command (the owner chose this), and Ask's rule still forbids the lead from running it.
- **Atomic `on`.** Create the marker with `ln` or `set -C`.
- **Unreadable marker.** The block message names how to clear it.
- **Runner output.** Bound it with `RLIMIT_FSIZE` and a tail read of the last ~64 KB.
- **Accepted as they are** (owner, at triage), per review-debt 26 items 1–4:
  - node resolution climbing into the main checkout;
  - checkouts kept when a check writes untracked files;
  - the list judged by the commit that edits it;
  - environment passthrough.
- **Machine rule.** Both scripts kill processes or remove worktrees, so each gets a `/cso` and an `/adhd` review of its file before merge. Findings are fixed in this PR or listed for the owner.

## Testing Decisions

- The seams are the existing process tests: `tests/test_run_guard.py` and `tests/test_acceptance.py`. They take about 20 s each, so run them only when the scripts change.
- Each fix gets one test that fails without it, where the platform allows. Where it doesn't (the signal timing), the PR says what was checked by hand.
- Set `TMPDIR` outside any checkout, because the run guard is live.
- There is no deployed environment.

## Out of Scope

- Removing the `off` line from the block message.
- Moving acceptance checkouts out of `.claude/worktrees/`.
- Review-debt 26 items 1–4. Those are kept by owner decision.

## Tickets

- `.scratch/script-hardening/issues/01-run-guard-loose-ends.md`
- `.scratch/script-hardening/issues/02-acceptance-runner-loose-ends.md`

## Comments
