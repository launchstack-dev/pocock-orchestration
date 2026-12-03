# 26: bin/acceptance findings listed, not fixed, in PR #14

Status: needs-triage
Blocked by: None
Source: the owner-required `/cso` (run 1796330286056-4afbd0c57b82fd2a, partial: its search helper failed) and `/adhd` reviews of `skills/autopilot/bin/acceptance` at c061c3a, 2026-12-03.

Fixed in PR #14: a caller's SIGTERM/SIGHUP now cleans up, the success path escalates to SIGKILL, `pipefail`, ids without spaces, a timeout of at most 86400, the caller passes `refs/remotes/origin/<base>`, and the runner is called in the background with an `exit=` log.

## Listed for the owner (each conflicts with the spec or a machine rule)

1. **Node resolution climbs into the main checkout** (adhd 4, confirmed). Checkouts live under `<main>/.claude/worktrees/`, so `require()` finds the main checkout's untracked `node_modules` and a check can pass on an undeclared dependency. Moving checkouts out of the repo breaks the worktree-location rule (spec A4).
   ➡️ Keep the location. The charter's `setup` installs dependencies, and Node prefers the checkout's own `node_modules`.
2. **A check that writes untracked files, or a setup or check that edits a tracked file, keeps its whole checkout** (adhd 7, confirmed), possibly once per merge in a long run. Cleaning it would mean the runner deletes files, which A4 forbids.
   ➡️ Keep A4. The runner prints the fix. The charter now says `setup` uses a frozen install and no command edits tracked files (PR #14, round 2). Charter authors gitignore test output.
3. **The list is judged by the commit that may have edited it** (adhd 8). Only D2's merge-gate rule stops a merged PR from weakening the list.
   ➡️ Keep D2 as the control. A charter-time blob check would need a new input.
4. **Checks inherit the lead's whole environment** (cso own-read 1), and a red check's last 20 lines reach the transcript.
   ➡️ Keep the passthrough, because e2e checks need credentials. The charter could say that checks never print their environment.

## Smaller, fix when the runner is next touched

- Output is unbounded (adhd 5, cso own-read 2): set `RLIMIT_FSIZE` in `preexec_fn` and seek to the last ~64 KB before reading the tail.
- A second signal during the 5 s grace period skips the SIGKILL (cso b2f857f3).
- A failed `git worktree add` leaves the empty mkdtemp directory with a misleading "Kept" message (cso 23be232c).
- Run from a submodule, the checkout root lands under `.git/modules/` (cso e74376d1).
- A `setsid` or daemonizing child escapes the group. The charter now says checks keep servers in the foreground.

## Comments
