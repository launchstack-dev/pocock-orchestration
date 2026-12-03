# 01: The run decides "done" with `bin/acceptance` (tracer bullet)

Status: resolved (merged to integration)

Weight: Standard. A new ~70-line script, bounded, but it kills process
groups and removes worktrees, so the owner's rule requires `/cso` and `/adhd`
on it before merge.

Blocked by: None (can start immediately). D1 on the spec's decision list is
`(pending owner)`; build on the recommendation.

## Parent

`.scratch/acceptance-runner/spec.md`

## What to build

The thinnest complete path from the charter's list to the `/goal` verdict:
the charter writes the acceptance list in its new shape, the run calls
`bin/acceptance` for its baseline, after each merge, for the report and for
the stop rule, and the launcher asks for that command's output. After this
ticket an unattended Claude run decides "done" from one command's last line.

- **The runner** (`skills/autopilot/bin/acceptance`, python3 stdlib,
  executable, ≤ 70 lines): interface, checkout, setup, timeouts, process-group
  cleanup, output format, exit codes and validation exactly as the spec's
  A1–A11.
- **The test** `tests/test_acceptance.py`: cases 1–8 from the spec's Testing
  Decisions, modelled on `tests/test_run_guard.py`.
- **Charter step 1** (`SKILL.md` ~:131): the format becomes
  `{"setup": "<optional install command>", "checks": [{"id", "measure",
  "check", optional "timeout"}]}`; keep the literal `"check": "owner"` and the
  "no pass/fail state in the file" sentence. Step 5's commit line still names
  `acceptance.json`.
- **`/autopilot run`** (`SKILL.md` ~:288–327): add the **Acceptance checks**
  paragraph (spec A12) once; the first turn (~:293), each turn step 1
  (~:302), step 5's report (~:315) and the stop rule (~:316) name it instead
  of re-explaining; the stop rule says "when `bin/acceptance` exits 0"; the
  closing reviewer gets the runner's output (A13). Add D2's one line (a unit's
  PR that changes the list parks), labelled for the owner in the PR body as
  pending.
- **Launcher** (~:326): completion means the last turn shows the full output
  of `bin/acceptance origin/<base>` ending `verdict: DONE`, or each red id
  naming the human decision, user-assigned ticket or hard stop it waits on;
  the rest of the condition unchanged. It gets shorter, not longer.
- **`tests/test_skills.py`:** update `test_run_is_done_when_the_acceptance_checks_pass`
  as the spec says (line 208's phrase replaced; `bin/acceptance` named in
  charter, run and launcher).

## Acceptance criteria

- [ ] `python3 -m pytest -q` is green, including every case in `tests/test_acceptance.py`; paste the output.
- [ ] Running `skills/autopilot/bin/acceptance HEAD` in a scratch repo prints the spec's format and the last line is a `verdict:` line; paste one DONE and one NOT DONE output.
- [ ] After the test run, `git worktree list` in this repo shows no `acceptance-*` checkout and `ps` shows no leftover `sleep` from the tests.
- [ ] In SKILL.md, the run section explains how to run the checks in one place; "every acceptance check" appears nowhere in the run section.
- [ ] The launcher names `bin/acceptance` and asks for its verdict line; it is shorter than before.
- [ ] `/cso` and `/adhd` reviews of `skills/autopilot/bin/acceptance` ran and their findings are resolved or listed in the PR (owner rule for scripts that kill processes or remove worktrees).
- [ ] The script is ≤ 70 lines and imports only the standard library.

## Notes for the implementer

- Run each command with `start_new_session=True`, output to `tempfile.TemporaryFile()` (not a pipe: a backgrounded child keeps a pipe open and `communicate()` hangs), `stdin=DEVNULL`, `CI=true` unless set; `os.killpg` the group after every command, ignoring `ProcessLookupError`.
- Worktree removal goes in `finally`, also on `KeyboardInterrupt`. Never `--force`; on refusal print the path and the fix to stderr and keep the exit code.
- Main checkout = parent of `git rev-parse --path-format=absolute --git-common-dir`, so it works from inside any worktree.
- Stop what you start: tests use builtins and `sleep`; record nothing long-running; clean with `cc-clean`; remove any worktree you create with `git worktree remove` (never `--force`).
