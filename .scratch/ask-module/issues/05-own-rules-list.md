# 05: Ask joins autopilot's own-rules list

Status: resolved (merged to integration)
Blocked by: 02, 03, 04, and owner decision D1 (spec's Decision list)
Weight: Lite. It is a three-line wording change in three files, with no behavior change.

## Parent

`.scratch/ask-module/spec.md`

## What to build

Once D1 is 👍, the lists of autopilot's own rules name Ask in place of the separate "arbiter" and "charter and panel" entries. Readers then find the rule where the repo says its own rules are listed.

- `skills/autopilot/SKILL.md:10` own-rules sentence.
- `CLAUDE.md` "Working in this repo": the "Today that is …" list.
- `README.md:9`: "Autopilot adds only three rules of its own". That line is already stale (it omits the charter, panel and run).

On ✗, close this ticket with D1's answer as the reason.

## Acceptance criteria

- [ ] All three lists name the same set of own rules, with Ask among them and a "why no pack does it" clause in SKILL.md.
- [ ] `python3 -m pytest -q` passes.

## Comments

- 2026-12-03: owner accepted every recommended decision (A–P in the planning thread); this ticket waits only on its `Blocked by:` tickets now.

## Comments

- 2026-12-03 orchestrator: README no longer has an own-rules list (role-policy removed its rules section), so D1 changes two lists: SKILL.md's intro and CLAUDE.md.
