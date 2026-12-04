# 03: Close the gaps in the run guard's patterns

Status: ready-for-agent
Blocked by: None (can start immediately)
Weight: Standard. It changes the guard that enforces the run's hard stops, so it gets an `/adhd` review.

## Parent

`.scratch/security-review/spec.md`

## What to build

While a run is active, the guard blocks the commands behind review-debt 28 items 1–5. The issue names each finding by ID and file:line; the spellings are in its sources (the `/cso` run it cites, the `/adhd` delegate thread `prf-1203-06-adhd-r1` and the run's final message to the owner). This repo is public: spellings go only into `tests/test_run_guard.py`, never into PR bodies, commit messages, review comments or the tracker.

## Acceptance criteria

- [ ] One blocked-list case per finding (items 1–5) in `tests/test_run_guard.py`, each red at the base and green at the candidate.
- [ ] No category is added; `run-guard.sh status` output is byte-identical to the base.
- [ ] Commands the guard allows today and should still allow (existing allowed-list cases) still pass.
- [ ] Every new or changed nonzero exit prints one line saying why (review-debt 29 item 4).
- [ ] **Race-report flake (found 2026-12-04 at launch):** `test_concurrent_on_calls_with_different_ids_exactly_one_wins` fails about once in 140 racing rounds under load. The loser still exits 1, but prints `run: unknown` and the `rm -r <marker>` remedy for a healthy marker instead of naming the winner. Diagnose it with Pocock `diagnosing-bugs` and fix the root cause in `on`'s lost-race path. The test then passes 10 consecutive runs.
- [ ] An `/adhd` review of `run-guard.sh` at the candidate; findings fixed or listed for the owner by ID only.
- [ ] `tests/test_run_guard.py` and the full suite are green.
