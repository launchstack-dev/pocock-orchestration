# 02: The charter dry run and T3's unattended run use the runner

Status: resolved (merged to integration)

Weight: Lite. Prose consolidation in two files against a runner that
already exists and is tested; clear acceptance criteria.

Blocked by: 01

## Parent

`.scratch/acceptance-runner/spec.md`

## What to build

The two remaining places that re-explain how to run the acceptance checks
call `bin/acceptance` instead, so the owner's dry run executes exactly what
the run will execute, and a T3 orchestrator runs the same command a Claude
lead does.

- **Charter dry run** (`SKILL.md` ~:133): commit the draft list on the charter
  branch, then `bin/acceptance <charter-branch>` and show its output (red is
  expected; exit 2 or a check that errors for the wrong reason gets fixed now,
  including `setup`). Step 5 already commits through a PR; say the dry-run
  commit is that PR's branch.
- **Charter without `acceptance.json`** (`SKILL.md` ~:297): the trigger is
  `bin/acceptance` exiting 2 with "no docs/agents/acceptance.json"; the rest
  unchanged.
- **T3.md Unattended run** (~:72–76): the orchestrator runs `bin/acceptance`
  as a host command (the runner makes its own clean checkout, so "never in a
  builder's worktree" is dropped as now mechanical) and saves the verdict line
  and SHA in the tracker parent with the other checkpoints. The two rules that
  hold for both harnesses ("a unit's report of green is merge-gate evidence
  only" and "each brief names the acceptance ids") were moved to SKILL.md in
  01; T3.md points there. The `/goal`-is-Claude-only paragraph and the
  closing-check route stay; leave "step 6 of `/autopilot run`" for candidate 6.
- **`tests/test_skills.py`:** T3.md's Unattended run names `bin/acceptance`;
  "every acceptance check" and "clean checkout of the base branch" appear in
  neither SKILL.md nor T3.md.

## Acceptance criteria

- [ ] `python3 -m pytest -q` is green; paste the output.
- [ ] `grep -n "every acceptance check\|clean checkout of the base branch" skills/autopilot/SKILL.md skills/autopilot/T3.md` returns nothing; paste it.
- [ ] T3.md's Unattended run section is shorter than at HEAD e38126d and names `bin/acceptance` once.
- [ ] The charter's dry run step names `bin/acceptance` on the charter branch.
