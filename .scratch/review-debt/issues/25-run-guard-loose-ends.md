# 25: Run guard loose ends from PR #13's code review

Status: needs-triage
Blocked by: None
Source: PR #13 code-review (hard-stops), 2026-12-03.

## What was deferred

- **Self-disarm.** The block message prints the exact `off` command (spec user story 9). An agent that reads it can turn its own guard off. `off` is not itself a stop. Ask now says the lead never runs `off` to get past a block (PR #13 round 2); the guard still can't enforce that.
- **Same-day run ids.** The run id is the repo folder name plus the date (run-launch D2). Two runs in one repo on one day share an id, so the second `on` reads as a resume, and the first run's `off` unguards the second.
- **Unreadable marker.** A marker that exists but can't be read (a dangling symlink, wrong permissions) blocks every guarded command. `off` now exits 1 for it, but nothing prints a way to clear it.
- **`on` race.** Two concurrent `on` calls can both pass the existence check, and the second `mv` wins. `ln` or `set -C` would make creation atomic.
- **Size.** The guard is 108 lines against the spec's 50–60. Ticket 03 gives the reason.

## Proposal (recommended)

➡️ Leave the `off` line in the block message (the owner chose it); Ask's rule covers agents that follow the skill. Take the run id from the launch time to the minute, which keeps D2's no-prompt-file rule. Fix the other three when the guard is next touched.

## Comments
