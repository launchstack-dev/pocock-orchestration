# 03: fable-prompt-engine points at the runner

Status: wontfix

Weight: Lite. Two phrase swaps in one file; the only risk is that the file
is global and unversioned.

Blocked by: 01. Also waits on D3 (owner's yes to edit a global
`~/.claude/` skill from a project session); move to `ready-for-agent` on 👍.

## Parent

`.scratch/acceptance-runner/spec.md`

## What to build

The skill that writes the charter and the `/goal` describes the dry run and
the completion condition in the runner's terms, so a launcher it writes asks
for `bin/acceptance`'s verdict, matching autopilot's template.

- `~/.claude/skills/fable-prompt-engine/SKILL.md` ~:82: "the dry run, which
  runs every check once" → "the dry run, which runs `bin/acceptance` once on
  the charter branch".
- ~:86: "asks for surfaced check output" → "asks for `bin/acceptance`'s
  surfaced output and its verdict line". Keep "it never copies the checks".
- ~:28 stays (it names the list as the run's state, which is still true).
- ~:83 ("every acceptance check other than `owner` green on the base
  branch") may stay: it states done, not mechanics. Change it only if 01's
  wording of done differs.

## Acceptance criteria

- [ ] A backup of the file is in the session scratchpad before the edit; its path is in the report.
- [ ] `diff` between backup and edited file shows only the lines above; paste it.
- [ ] `grep -n "bin/acceptance" ~/.claude/skills/fable-prompt-engine/SKILL.md` shows lines 82 and 86.
- [ ] Nothing in this repo changes in this ticket.

## Comments

- 2026-12-03: owner accepted every recommended decision (A–P in the planning thread); this ticket waits only on its `Blocked by:` tickets now.
- 2026-12-03: superseded by run-launch ticket 03 (the engine hands off to `/autopilot launch`), which the owner approved.
- 2026-12-03: its front-door parts are superseded by run-launch 03, which deleted the engine's "Autopilot front door" section.
