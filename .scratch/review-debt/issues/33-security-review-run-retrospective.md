# 33: rule changes from the security-review run's retrospective

Status: needs-triage
Blocked by: None
Source: D1 in `.scratch/security-review/spec.md` (run `pocock-orchestration-2026-12-04-0418`, delegate `sr-1204-retro`). The owner accepted the recommendation on 2026-12-04. The item numbers are D1's.

1. **A shared must-allow list for the guard.** `tests/test_run_guard.py` and `CLAUDE.md`: one parametrized list of ordinary commands the guard must allow (commit messages and PR bodies that mention guarded words, read-only listings, searches), kept green by every pattern change. Correct `CLAUDE.md`'s "about 20 s" for the process-spawning tests.
2. **Guard findings go to a private file.** Build's **Security** step and `T3.md`: each reviewer writes a guard or runner finding's detail to a file outside the repo and returns the path; the lead assigns the finding IDs.
4. **A NOT ASSESSED is rerun once.** Build's **Security** step and `T3.md`: rerun once at the same head before parking, and the park entry recommends a rerun. Settle "once per PR, at the head" against "re-decide at every head". Add the reviewer-brief sentence to the ticket and PR review dispatch.
5. **Which `/adhd` findings get fixed.** Build's **Security** step: fix findings that are new in the diff or inside the ticket's named items, list the rest in one review-debt ticket by ID, and limit a later `/adhd` round to the fix diff.

Declined: item 3 (the lead waiting inside a tool call). Not now: item 6 (`cc-clean` removing a throwaway repository in a scratchpad), a machine-wide script that needs its own reviews.

➡️ Recommended: `enhancement`, `ready-for-agent`. Items 2, 4 and 5 edit the same step, so they are one ticket. Item 1 touches only `tests/test_run_guard.py` and `CLAUDE.md`. Group with review-debt 32 (setup's gstack install line, `SKILL.md`) and review-debt 31's A1 (`run-guard.sh`) by shared files.

## Comments
