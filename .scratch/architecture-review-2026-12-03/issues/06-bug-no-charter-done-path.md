# 06 Bug: a no-charter run on named specs has no DONE path

Status: needs-triage
Category: bug
Blocked by: None
Parent: `.scratch/architecture-review-2026-12-03/parent.md`

## Where

- `skills/autopilot/SKILL.md:331`: **No charter yet**
- `skills/autopilot/SKILL.md:353`: **Stop**, "when `bin/acceptance` exits 0"
- `skills/autopilot/SKILL.md:308`: completion condition (a), which needs `verdict: DONE`
- `skills/autopilot/bin/acceptance:37`: without `docs/agents/acceptance.json` the `git show` fails and the script exits 2
- `docs/how-it-works.md:189`: advertises "launch with specs named … needs no charter"

## Failure scenario

1. The owner launches on two named specs with no charter.
2. Both specs merge.
3. **Pick** finds nothing takeable, but `bin/acceptance` exits 2, so neither **Stop**'s "exits 0" nor completion condition (a) can ever hold.

The run can only end under (b), reported as "stopped early", even though it finished everything it was asked to do. A careless lead could instead keep looking for work until it hits the turn bound.

## Fix direction

When there is no charter, the completion condition's done is "every named spec merged" (the status table shows each one merged). Launch's **Brief** fills that variant on the unmerged-charter path. Fix this before 01; 01 would later absorb it as a run mode.

## Comments
