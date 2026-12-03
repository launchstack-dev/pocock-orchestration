# Architecture review 2026-12-03

Status: needs-triage
Category: enhancement
Direction: the overall flows, command UX, and whether the run's sequence is enough for a long unattended Fable session to execute.

From `/autopilot architecture`: `improve-codebase-architecture`'s **Explore** (fresh explorer) and **Present candidates as an HTML report**. The top candidate's main claim and bugs B1–B3 were checked against the code by the orchestrator. The report is at `/private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/architecture-review-20261203-164803.html`. It is temporary (swept after 24h idle), so these issues are the record.

## Candidates, in the order to tackle them

1. [01 Deepen: one run-state module the lead reloads](issues/01-run-state-module.md) · Strong
2. [02 Deepen: Preflight as a script](issues/02-preflight-script.md) · Strong
3. [03 Deepen: the lead runs build; a unit is one role dispatch](issues/03-lead-runs-build.md) · Strong
4. [04 Deepen: one status-and-closing-list definition](issues/04-run-status-view.md) · Worth exploring · Blocked by 01
5. [05 Deepen: Ask's mode resolution as one table](issues/05-ask-mode-table.md) · Worth exploring

Live bugs:

- [06 Bug: a no-charter run on named specs has no DONE path](issues/06-bug-no-charter-done-path.md)
- [07 Bug: a plan held on a human decision can be re-dispatched every turn](issues/07-bug-held-plan-redispatch.md) · linked from 01
- [08 Bug: the turn tally is lost on a mid-wave compaction](issues/08-bug-turn-tally-compaction.md) · linked from 01

## Top recommendation

01, the run-state module. Bugs 07 and 08, and review-debt 27's first gap, all come from the run's state never being written down. Report, Stop and resume would all read from it. 02 is the cheapest win and can ship alongside it, since it touches launch and run's **First turn**, not the loop.

06 is the smallest live fix and doesn't need 01. docs/how-it-works.md now advertises "launch with specs named, no charter", and that mode currently ends as "stopped early".

## Timing

There is no freeze. The owner needs runs working soon for other projects, so the live bugs come before the candidates that would fix them structurally. Restructuring run and launch will break the tests that pin section names and cross-citations (`tests/test_skills.py:1283-1292`, `:1441-1472`, `:1628-1636`, `:1664`). Plan those edits with each ticket.

## Comments
