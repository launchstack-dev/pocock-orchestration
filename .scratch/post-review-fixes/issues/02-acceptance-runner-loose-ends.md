# 02: Acceptance runner loose ends

Status: built, in PR #21 (parked on D3 in the spec)
Blocked by: None (can start immediately)
Weight: Standard. A script that kills process groups and removes worktrees, so it needs the `/cso` and `/adhd` reviews.

## Parent

`.scratch/post-review-fixes/spec.md`

## What to build

Review-debt 26's "Smaller, fix when the runner is next touched" list is the contract:

- bounded check output;
- a second signal during the grace period still ends in SIGKILL;
- a failed `git worktree add` leaves no empty directory and no "Kept" message;
- the checkout root is correct when run from a submodule;
- the setsid note is confirmed covered by the charter rule.

The `bin/acceptance` interface stays the same: its arguments, exit codes 0, 1 and 2, and the verdict line.

## Acceptance criteria

- [x] A check that prints far past the limit can't grow its output file without bound, and the tail is still shown (test).
- [x] A second signal during the grace period still ends in SIGKILL (test, or a by-hand check stated in the PR).
- [x] A failed worktree add leaves nothing behind and says so (test).
- [x] Run from a submodule, the checkout lands in the submodule's `.claude/worktrees/` (test).
- [x] The exit codes and verdict line are unchanged.
- [x] `/cso` and `/adhd` have run on `bin/acceptance`. Their findings are fixed or listed for the owner.
- [x] `python3 -m pytest -q` is green.

## Comments
