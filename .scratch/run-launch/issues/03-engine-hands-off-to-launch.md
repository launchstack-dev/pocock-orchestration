# 03: fable-prompt-engine hands an autopilot run to `/autopilot launch`

Status: resolved (merged to integration)
Blocked by: 01. It also waits on the owner's 👍 on D3 (editing a global `~/.claude/` skill from a project session). It supersedes acceptance-runner 03 and the front-door bullet of named-steps 05.
Weight: Lite. It deletes a copied section and adds a pointer. The only risk is that the file is global and unversioned.

## Parent

`.scratch/run-launch/spec.md`

## What to build

A user who asks `fable-prompt-engine` to set up an unattended run in a repo is handed to `/autopilot launch`. The engine keeps its generic modes and the Fable guidance, and stops carrying a second copy of autopilot's start.

- **Back up first.** Copy `~/.claude/skills/fable-prompt-engine/SKILL.md` to the session scratchpad.
- **Frontmatter description.** "in a repo, turns goals … into an autopilot charter plus a /goal …" becomes: in a repo, an unattended plan-and-build run is started by `/autopilot launch`, and this skill hands off to it.
- **The `autopilot-run` mode** in **Classify the prompt job** becomes one line: read `~/.claude/skills/autopilot/SKILL.md` and follow `/autopilot launch`. The engine writes no prompt file for it.
- **The "Autopilot front door" section** (all four steps and the "Goal and spec" paragraph) shrinks to that same pointer. Fold it into the mode line if the section would be empty.
- **Unchanged:** the File-backed /goal rule, the prompt flex block section, the references and `scripts/`. They serve the engine's other modes.
- **Tests** in `tests/test_skills.py`, skipped when the engine isn't installed: spec check 5 (the engine names `/autopilot launch`, has no "Autopilot front door" heading, and has no "follow ~/.claude/skills/autopilot/SKILL.md") and spec check 6 (every quoted steering line in run's **Steering the lead** occurs verbatim in `references/fable-5-agent-guidance.md`).

## Acceptance criteria

- [ ] The backup path is in Comments, along with `diff <backup> <edited>`. The diff touches only the description, the `autopilot-run` mode line and the front-door section.
- [ ] Checks 5 and 6 are shown red (check 5 against the unedited engine; check 6 by changing one word in a scratchpad copy of the guidance and pointing the test at it), then green.
- [ ] If acceptance-runner 03 or named-steps 05's front-door bullet is still open, a Comment on each says it is superseded by this ticket.
- [ ] Nothing else under `~/.claude/` changes.
- [ ] `python3 -m pytest -q` is green.

## Comments
- 2026-12-03: owner said yes to Q–T (run-launch D1–D4). This ticket now waits only on its `Blocked by:` tickets.
- 2026-12-03: done on the integration branch. Backup: `.scratch/run-launch/backups/fable-prompt-engine-2026-12-03/SKILL.md`; `diff <backup> ~/.claude/skills/fable-prompt-engine/SKILL.md` is saved beside it as `SKILL.md.diff` (24 lines). It touches the description, the `autopilot-run` mode line and the front-door section (deleted). It also changes step 2's parenthetical, which pointed at the deleted section's charter interview, to "(not for `autopilot-run`)". Nothing else under `~/.claude/` changed. Checks 5 and 6: check 5 was red against the unedited engine; check 6 has a mutation test (`test_steering_check_catches_a_changed_word`). The named-steps front-door tests (`test_front_door_cites_build_setup_check_instead_of_listing_it`, `test_front_door_charter_step_has_no_sentence_fragment`) and the then-unused `sentence_fragments` helper are deleted, because the section they read is gone.
