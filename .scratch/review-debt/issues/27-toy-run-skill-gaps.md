# 27: skill gaps the first T3 toy run found

Status: needs-triage
Blocked by: None
Source: the retrospective of run `autopilot-toy-run-2026-12-03` (run-launch ticket 02's end-to-end toy run, 2026-12-03), relayed in the run's closing list as D2–D5. The run reached `verdict: DONE`. None of these blocked it, but each made the lead improvise.

1. **A local-markdown tracker can't record run state during a run.** The parent, the tickets and the checklist are files on `main`, and pushing to `main` is a guarded stop. The lead put its record on a `run/<run id>` branch with a draft PR that the owner merges. Launch's run-notes comment hits the same wall. Launch now posts it before the thread starts, but on `main` that is a commit by the owner.
   ➡️ Add a rule: a local-markdown tracker's run record goes on `run/<run id>`, pushed each wave, with its draft PR in the closing list, and `Status: closed` is defined in `docs/agents/triage-labels.md`.
2. **T3.md doesn't say how to open, review and merge PRs.** T3's create tool opens a PR only from the thread's own branch.
   ➡️ Add three lines to T3.md: `gh pr create --draft --head <integration branch>` to open, T3 `pull_request_merge` with `expectedHeadSha` (the `--match-head-commit` equivalent), and `gh pr review --comment` for reviews.
3. **The merge gate doesn't define a clean PR review,** and one GitHub account can't approve its own PR.
   ➡️ Define it: a `--comment` review whose first line is `PR review of <head> against <base>: CLEAN` or `NOT CLEAN`, read for the current head.
4. **No case for a ticket with nothing to test.** The lead skipped the TDD worker and used the ticket's acceptance command, failing at the base, as its red-first evidence.
   ➡️ Add that exemption under `## Roles` (TDD-worker handoff), limited to tickets with no code.

Run's own decisions D1 (merge the toy repo's run-record PR #2) and D6 (tighten the toy's check to the file's content) are moot: the toy repo is archived.
