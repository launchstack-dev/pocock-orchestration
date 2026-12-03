# 02: Plan, setup, flows and T3 questions go through Ask

Status: resolved (merged to integration)
Blocked by: 01
Weight: Standard. It changes how unattended planning answers pack skills' questions (gstack spawned mode), and it implements D2's pending recommendation.

## Parent

`.scratch/ask-module/spec.md`

## What to build

Every remaining question site uses Ask, so a planner under `plan --auto` or `--auto-grill` never waits on AskUserQuestion, including inside gstack skills.

- **Setup:** the pack-install question and the run-guard registration become `ask:` calls. Behavior is unchanged, because setup is attended.
- **Plan step 1, `--auto-grill`:** point to Ask. Ask gets the `--auto-grill`-without-charter policy from D2 (pending owner): new seam, deleted owner-facing command or flag, or ADR/CLAUDE.md contradiction go to human; the arbiter approves the rest.
- **`plan --auto`:**
  - "Nothing in `--auto` waits" keeps its list of covered skills, each named as an ask;
  - the `/design-shotgun` pick is an ask, with every variant linked from the answer;
  - grilling's closing confirmation is an arbiter call;
  - wayfinder's grilling and prototype tickets "are asks", and the override note in the map's `## Notes` stays.
- **Ask, gstack unattended:** gstack skills run with `GSTACK_SESSION_KIND=spawned`. Pending gate items, and auto-picks on topics above `agent`, are re-asked through Ask.
- **`skills/flows/SKILL.md:55`:** "Unattended, these are asks (autopilot's Ask)."
- **`skills/autopilot/T3.md`:**
  - :56: unattended planners return their asks, and the orchestrator posts human-tier entries;
  - :68: the checkpoint records open entry ids.

## Acceptance criteria

- [ ] AskUserQuestion appears in SKILL.md only inside `## Ask`. The test from 01 is extended to the whole file.
- [ ] `plan --auto` no longer restates tier semantics. Each covered skill is still named there (`test_plan_auto_never_waits_for_the_user` passes).
- [ ] Ask states the gstack spawned rule and the recheck of above-agent topics.
- [ ] Ask states the `--auto-grill` no-charter policy, marked `(pending owner: D2)` in the PR description until D2 is answered.
- [ ] flows and T3.md point to Ask and don't restate the tiers.
- [ ] `test_setup_installs_packs_first_with_one_approval` is updated to assert an `ask:` with a recommended answer. `python3 -m pytest -q` passes.
