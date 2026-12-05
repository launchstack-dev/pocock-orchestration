# 01: The role policy replaces the Models table (tracer bullet)

**What to build:** in plain Claude Code, every delegation in `/autopilot build` and
`/autopilot run` picks its model by naming a role. The model comes from the machine
routes file, through the Claude-native adapter. The autopilot skill's `## Models`
section is gone, and its content becomes the seed table setup writes when the routes
file is missing.

End to end, on this machine:

- `/autopilot routes show` in a plain Claude session prints, for each role, the
  Claude target resolved from the routes file. The builder resolves through the
  fallback column to Sonnet, and independent review to Sonnet.
- Run step 6's closing check names the independent code review role instead of
  "a fresh `opus` subagent".

See the spec's "The module", "The seam" and "One model table" decisions.

Blocked by: None (can start immediately). It assumes D0 and D3 as recommended (pending owner).

Status: resolved (PR #9, 8c4ef72)

Weight: Standard. It is prose and one test file with no runtime code, but it changes which model runs the merge-gating review on this machine (D3).

## Acceptance criteria

- [ ] **`## Roles` replaces `## Models`.** It states:
  - the roles;
  - the resolution order (machine, then repo, then run);
  - the single attempt rule: attempt 2 runs fresh on the same route, attempt 3 on the escalation route, and the work parks after attempt 3 fails;
  - what a failed attempt is, and the availability-fallback exception;
  - a reference to the arbiter's five-fixer cap, which it does not restate;
  - what each handoff records on the tracker parent;
  - that `~/.claude/rules/pstack-models.md` remains the source only for pstack's internal roles.
- [ ] **The Claude-native adapter paragraph** is in `## Roles`. It covers:
  - Agent `model` and `claude -p --model`;
  - the first Claude target in the route's order;
  - no Claude target: the session's model, plus a note in the report;
  - a missing or unreadable routes file: the seed, plus a note in the report.
- [ ] **The T3 precedence clause** at the top of the skill now says the T3 guide is the T3 adapter for `## Roles`.
- [ ] **Setup step 0** has a "Routes, once per machine" bullet with the seed table. It uses the routes file's row names, Claude aliases, and the attempt-three line. Setup writes the seed only when the routes file is missing.
- [ ] **No delegating step names a model.** This covers run step 3 and its retry bullet, run step 6, build step 9, build step 10 (`/cso`) and the arbiter: each names a role.
- [ ] **`--builder` and `--judge`** are defined as run overrides of the builder and fixer routes (including escalation) and of the arbiter and independent code review routes. The argument hint is unchanged.
- [ ] **`/autopilot routes`** gains one line: without T3, validate against the models the Agent tool accepts, and show the Claude-resolved target.
- [ ] **GLOSSARY.md** gains the four terms in the spec's proposals: Role, Attempt, Escalation route, Availability fallback.
- [ ] **ADR-0001 ¶8** gains the one-sentence "only model table" line.
- [ ] **Tests:** `tests/test_skills.py` replaces the two `## Models` phrase tests with two consistency tests:
  - no model names outside the allowed regions of the skill, and none in the T3 guide;
  - every role named in `## Roles` is covered by a seed-table row or declared as inheriting one.

  Each new test was shown red against `e38126d`'s text (mutation: restore "a fresh `opus` subagent"; the file is backed up to the scratchpad and copied back). `python3 -m pytest -q` is green.
- [ ] **Dry read:** `/autopilot routes show` in a plain Claude session prints the resolved Claude target per role. The output goes in the PR.

## Comments

Added the four role-policy definitions, recorded the machine routes file as the only model table in ADR-0001, and documented Agent model validation and target display for `/autopilot routes` without T3.

Dry read of `/autopilot routes show` in plain Claude, using `~/.config/autopilot/routes.md` with no run overrides:

```text
Orchestrator: current session model
Planner, heavy-review, arbiter: claude-opus-5-5
Independent code review: claude-sonnet-5-5
Builder, fixer: claude-sonnet-5-5 (availability fallback)
Builder, fixer, attempt 3: claude-opus-5-5 (escalation availability fallback)
TDD worker: claude-sonnet-5-5
Triage: claude-sonnet-5-5 (availability fallback)
Retrospective: claude-sonnet-5-5
Small read-only tasks: claude-haiku-5-5 (availability fallback)
```
