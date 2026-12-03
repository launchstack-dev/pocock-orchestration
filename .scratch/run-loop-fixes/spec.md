# Spec: three run-loop fixes for long unattended runs

Status: ready-for-agent

Source: `/autopilot triage` on 2026-12-03 of architecture-review-2026-12-03 bugs 06, 07 and 08 (their agent briefs are the contract for each behaviour). Owner-approved grouping: one spec, one ticket, one PR.

## Problem Statement

An owner who starts an unattended `/autopilot run` for many turns can lose the run to three gaps in the run loop.

- A run launched on named specs with no charter can't finish as done. It always ends as "stopped early".
- A plan held on a human decision is re-planned every turn until the turn bound.
- The turn tally is written only at wave reports. A compaction mid-wave makes the lead under-count, and it can overrun its `/goal` bound.

## Solution

1. On the no-charter path, done means every named spec is merged.
2. **Pick** skips a region whose plan waits on an open entry, until that entry is settled.
3. Every Roles **Record** checkpoint carries the turn tally, and **Reload state** resumes it from the latest checkpoint.

## User Stories

1. As an owner who launched a run on named specs without a charter, I want the run to report done when every named spec merged, so that a finished run doesn't read as "stopped early".
2. As that owner, I want a spec that is parked or waiting to still end the run under (b), so that unfinished work is never reported as done.
3. As that owner, I want the normal acceptance-based done to apply once a charter with an acceptance list lands mid-run, so that the stricter rule wins when it exists.
4. As an owner with a run going while I'm away, I want a plan held on my decision to wait instead of being re-planned, so that the run doesn't burn its turns re-grilling the same question.
5. As that owner, I want my reply to make the held region takeable again, with the next plan starting from the pushed plan branch, so that the work already done is kept.
6. As that owner, I want held regions to count toward "no unit is takeable", so that a run waiting only on me stops and reports instead of spinning.
7. As an owner of a long run, I want the turn tally to survive a compaction, so that the run stops near its bound with its (b) report written.
8. As the run lead resuming after a compaction, I want the latest checkpoint to carry the tally, so that I don't have to reconstruct it from wave reports.

## Implementation Decisions

- **Behaviour 1.**
  - Launch's **Brief** fills a no-charter variant of the completion condition: done means every named spec is merged, with the same status table, closing list, checklist and actions-taken requirements, and no `bin/acceptance` verdict requirement.
  - Run's **Stop** and **No charter yet** carry the matching done rule.
  - The charter path is unchanged. The docs that describe headless runs on named specs (how-it-works, reference) agree with it.
- **Behaviour 2.**
  - Run's **Pick** treats a region with a pushed `plan/<slug>` branch and an open entry it waits on as not takeable.
  - **Reload state**'s settling makes the region takeable again.
- **Behaviour 3.**
  - Roles **Record** checkpoint fields gain the turn tally.
  - Run's **Report** and **Reload state** resume the tally from the latest checkpoint.
  - The N−3 rule and the default bound are unchanged.
- **Citations.** Steps are cited by name, never by number (the suite enforces this). Edit one rule in one place, and grep README, GLOSSARY and docs/ for restatements of each rule before pushing.

## Testing Decisions

- The seam is the existing prose test seam, `tests/test_skills.py`. Add one test per behaviour that fails on the current text and passes after the change. Lowercase the expected strings, because the step-text helper lowercases.
- Prior art: `test_preflight_guard_check_lets_the_runs_own_first_turn_through` and `test_launch_start_has_a_t3_adapter_that_starts_the_run_thread`.
- Run `tests/test_skills.py` while iterating. The full suite runs once before the push, and its last line goes in the commit message.
- There is no deployed environment.

## Out of Scope

- The run-state module and the single status view (architecture review 01 and 04), which later absorb these rules.
- Any change to `bin/acceptance` or `bin/run-guard.sh`.
- Requiring a charter to launch.
- Changing Ask's tiers, the default turn bound or the N−3 rule.

## Further Notes

The three triaged issues stay the record of each bug. This spec's ticket closes all three.

## Tickets

- `.scratch/run-loop-fixes/issues/01-run-loop-fixes.md`

## Comments
