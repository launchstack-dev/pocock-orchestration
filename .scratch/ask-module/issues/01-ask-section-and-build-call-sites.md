# 01: Ask section, and build's four questions go through it (tracer bullet)

Status: resolved (merged to integration)
Blocked by: None (can start immediately)
Weight: Standard. It rewrites how every unattended question in build and run is answered, but touches no money, auth or data model.

## Parent

`.scratch/ask-module/spec.md`

## What to build

The end-to-end path for one kind of question: a call site in `build` writes `ask: … (recommended: …)`, and the new `## Ask` section decides who answers it, attended or under `/autopilot run`.

- **Add the `## Ask` section** before `## Models`. Its first line says why it's autopilot's own. It defines:
  - the call-site interface;
  - attended vs unattended;
  - tier selection: human → returned → panel → agent; unmatched is agent; attended commands are human; no charter means human;
  - the four tiers' semantics, moved verbatim from `plan --auto` with `plan --auto` keeping a one-line pointer;
  - the rule that subagents return their asks;
  - the decision-list location and the one entry format.
- **Convert build's four AskUserQuestion sites** (setup check, stale verify map with its `no reply:` clause kept, untriaged work, missing edges) to `ask:` calls.
- **Shrink run step 4** to one line pointing at Ask. Delete "The run never asks with AskUserQuestion". Replace step 3's no-questions sentence with "the brief says unattended".

## Acceptance criteria

- [ ] `## Ask` exists, and AskUserQuestion appears nowhere else in build or run.
- [ ] Each of build's four questions is an `ask:` with a recommended answer and a one-line reason. The stale-map question keeps `no reply: build with the current map`.
- [ ] Run step 4 no longer lists build's questions. Under a run, a missing setup resolves to `human`, which matches run's first turn.
- [ ] The tier semantics exist once, in Ask. `plan --auto` points to them.
- [ ] The decision-list entry template exists once, in Ask.
- [ ] Tests:
  - new: AskUserQuestion appears only in `## Ask` for build, run and plan;
  - new: every `ask:` carries `(recommended:`;
  - new: the entry template appears once;
  - `test_missing_setup_asks_then_runs_it` and `test_plan_auto_never_waits_for_the_user` are updated to match;
  - `python3 -m pytest -q` passes.
- [ ] The PR description walks build's four questions under `run` with the default charter (tier and reason for each) and states SKILL.md's before and after `wc -l`.

## Comments

- 2026-12-03 orchestrator: build has three asks, not four. verify-lifecycle (PR #8, landed after this spec was written) made build's **Verify-skill check** refresh a stale skill without a question, so the spec's stale-map ask is superseded (its own dependency note: the check moved into `/autopilot verify`). b2 had re-added the question; reverted in this commit and pinned by `test_verify_skill_check_refreshes_without_asking`.
