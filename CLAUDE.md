# pocock-orchestration

A global `/autopilot` skill: a thin sequencer over gstack, Matt Pocock's skills
and pstack. See [README.md](README.md).

`skills/autopilot/` and `skills/flows/` are symlinked into `~/.claude/skills/`, so
edits on the checked-out branch are live immediately.

## Working in this repo

- `python3 -m pytest -q` checks that every skill `SKILL.md` names is still
  installed. Run it after upgrading any pack. pstack checks skip until its
  plugin is installed; set `AUTOPILOT_REQUIRE_PSTACK=1` to make them fail.
- Add a rule to `SKILL.md` only when no pack skill does the job, and say so in
  the line. Today that is the arbiter (build fix loop and `--auto-grill`), the merge gate, filing architecture findings, the charter and panel (`plan --auto`), `/autopilot run`, and the `flows` skill (no pack maps user flows before grilling).
- The previous engine (frontier script, modes, gates) is in git history before
  the `autopilot/thin` branch.

## Agent skills

### Issue tracker

Issues live as markdown files under `.scratch/<feature>/`. See
`docs/agents/issue-tracker.md`.

### Triage labels

The five canonical roles, unchanged. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context. See `docs/agents/domain.md`.
