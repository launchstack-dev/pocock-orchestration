# 02: The guard owns on, off and status

Status: resolved (merged to integration)
Blocked by: 01
Weight: Standard — it changes the run's start and stop behaviour and the stale-marker semantics, with tests, but adds no new seam.

## Parent

`.scratch/hard-stops/spec.md`

## What to build

Turning the guard on and off becomes guard subcommands with exit codes, keyed by run id (the launcher's prompt slug):

- **`on <run>`** writes the marker with the run id and start time in the git common dir. With the same id it is idempotent, so a relaunch after a crash resumes. If another run's marker is present it refuses (exit 1) and prints that run and when it started.
- **`off <run>`** removes the marker only when it belongs to `<run>`.
- **`status [harness…]`** prints the active run (or none), the Claude adapter's registration (the hook entry in `~/.claude/settings.json`) and the `stops:` line. It exits nonzero if any named harness is unregistered. A harness with no adapter yet (`codex`) always reports missing.
- **Hook mode's block message** names the run, its start time and the exact `off` command. A legacy empty marker from the old `touch` still blocks, and its printed `off` command removes it.
- **Stale markers fail closed:** there is no TTL.

Prose changes:

- the run's First turn calls `on <slug>`, and on refusal stops and reports its output;
- the run's Stop rule and the turn-bound stop call `off <slug>`;
- the run intro and setup's once-per-machine step check registration with `status claude`;
- T3.md:12 says to run `status <each selected harness>`, and a nonzero exit keeps the run attended.

## Acceptance criteria

- [ ] Tests cover:
  - on → blocks;
  - off → allows;
  - `on` with the same id succeeds;
  - `on` with another id exits 1 and leaves the marker intact;
  - `off` with another id leaves the marker;
  - a legacy empty marker blocks and its printed `off` command clears it;
  - `on` outside a git repo errors.
- [ ] `status claude` exits 0 with a temp HOME whose settings.json registers the hook, and 1 without one. `status codex` exits 1.
- [ ] SKILL.md contains no `touch …autopilot-run` and no "remove that file". Every stop path of `/autopilot run` (the Stop rule and the turn bound) names `off <slug>`.
- [ ] `test_skills.py`'s run-section assertions still pass. `python3 -m pytest -q` is green.
- [ ] fable-prompt-engine's line "the run turns on autopilot's run guard itself" is still true. Don't edit that skill.
- 2026-12-03: run-launch D2 is approved (no prompt file), so the guard's run id is launch's run id (repo folder name plus date), not the prompt slug.
