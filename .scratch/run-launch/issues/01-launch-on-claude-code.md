# 01: `/autopilot launch` takes a repo from charter to a `/goal` line (Claude Code adapter)

Status: resolved (merged to integration)
Blocked by: None (can start immediately) in the tracker; it also waits on the owner's 👍 on D1 (new command) and D2 (no prompt file) in the spec's decision list.
Weight: Standard. A new subcommand section, run prose repointed and tests re-keyed. No money, auth or data model.

## Parent

`.scratch/run-launch/spec.md`

## What to build

The tracer bullet. The owner types `/autopilot launch` in a repo and ends with one `/goal` line to paste into a Fable session. The run it starts needs no prompt file.

- **The launch section.** Add `## /autopilot launch [repo]`, attended, just before `## /autopilot run`, with four named steps:
  - **Preflight:**
    - build's **Setup check**;
    - the charter merged with `## Parent` and the acceptance list, or `/autopilot charter` now;
    - the acceptance baseline on the base branch, which must not exit 2. Use `bin/acceptance` if acceptance-runner 01 has landed, otherwise "run every check once";
    - guard coverage. Use `run-guard.sh status claude` if hard-stops 02 has landed, otherwise setup's existing registration check. Also check that no other run is active.
  - **Brief:**
    - the run id: repo folder plus date, or the active run's id on resume;
    - the completion condition;
    - run notes, as one comment on the parent;
    - the bound: default 100 `(assumed)`, which plain language can override.
  - **Confirm:** one attended ask with the recommended answer "start", showing the run id, parent, bound, model and condition.
  - **Start:** the Claude Code adapter prints the filled `/goal` line and says to start a session in the repo on Fable at high effort and type it.
- **Move the launcher.** Run's **Launcher** template moves into **Brief**, which becomes its only copy, and stops reading a prompt file. It starts: "Follow `~/.claude/skills/autopilot/SKILL.md` `/autopilot run` as run `<run id>` for `<parent issue>`…". The rest of the condition is unchanged, apart from acceptance-runner's own edits.
- **Repoint the run section:**
  - the intro says "start it with `/autopilot launch`";
  - **First turn** cites launch's **Preflight**, and a miss stops and reports. Leave the guard's on/off lines alone (candidate 3);
  - **No charter yet** says "named in the completion condition";
  - **Steering the lead** gains the one authority-order line from the spec's "What moves where" table.
- **Help and argument hint.** Add `launch` to the argument hint. The help row "Goals or a feature list…" names `/autopilot launch`, which runs `/autopilot charter` first when there is none.
- **Tests:** spec checks 1, 2, 3 and 7 in `tests/test_skills.py`.

## Acceptance criteria

- [ ] `grep -n "prompts/" skills/autopilot/SKILL.md skills/autopilot/T3.md` prints nothing.
- [ ] The `/goal` template occurs once in SKILL.md, inside the launch section. Filled with realistic values it is under 4,000 characters; paste the length.
- [ ] Run's **First turn** cites launch's **Preflight**, and the named-steps resolver test passes.
- [ ] Each new test is shown red against a scratchpad copy of the old text, then green. Paste both runs.
- [ ] **Dry run, end to end.** Make a scratchpad git repo with a minimal `CLAUDE.md` (an `## Agent skills` block and a routing block carrying the `<!-- autopilot` marker), a charter with `## Parent` pointing at a local `.scratch` issue, and a one-check `acceptance.json`. Follow the launch section up to **Start** without starting a run, and paste the `/goal` line it prints. Then remove the acceptance list and show that **Preflight** stops with the "charter without acceptance list" remedy. Delete the scratch repo with `cc-clean`.
- [ ] `python3 -m pytest -q` is green.

## Comments
- 2026-12-03: owner said yes to Q–T (run-launch D1–D4). This ticket now waits only on its `Blocked by:` tickets.
