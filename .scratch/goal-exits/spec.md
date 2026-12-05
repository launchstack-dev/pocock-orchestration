# Spec: `/goal` launchers that can actually pass

Status: resolved via PR #10

Written 2026-12-03 from a retro on three unattended runs. Self-contained: a session with no other context can build from this.

## Problem

The `/goal` launchers that `fable-prompt-engine` and `/autopilot run` emit end with clauses that can become permanently false. The `/goal` evaluator reads every clause as "must be true to finish", sees only the conversation, and runs no tools. Once such a clause is false, the stop check refuses every stop until the user clears the goal, even when all the work is done.

Evidence (stop-hook refusals found in session transcripts):

| Run | Refusals | Clause that could never pass | What happened |
|---|---|---|---|
| zero-stack #213 | 22 | "Stop after 30 turns" | All three PRs passed every gate; the run took more than 30 turns. |
| party-app | 51 | "No hard-stop action executed" | A builder ran `bun run doctor`, which contacted the remote. It cannot be un-run. |
| nonprofit-factory | 27 | "no takeable unit remaining" | Open issues were grouped rather than classified one by one, and new buildable issues kept appearing. |

## Root causes

1. **A budget and an invariant are written as completion conditions.** Both templates end with `No hard-stop action executed. Stop after <N> turns and show the same table.` After turn N+1, or after one hard-stop action, the condition is false for the rest of the session.
2. **The turn bound cannot be measured.** The lead has no turn counter, and background-task notices and check-ins each cost a turn. A flat 30 was too small for three tickets with 25-minute matrix runs and several review rounds.
3. **A violation has no exit.** The template says what to do when a hard stop is *required*, not what counts as done when one was *executed* or the bound was passed. The honest report is exactly what keeps the check red.
4. **Open-ended scope.** "No takeable unit remaining" moves as the tracker changes.

## Files to change

- `~/.claude/skills/autopilot/SKILL.md`: the launcher under `/autopilot run` (near line 328) and the "Each turn" / "Stop" steps above it.
- `~/.claude/skills/fable-prompt-engine/references/cli-goal-output.md`: the launcher template (near line 58), its Rules list and its checklist (near line 100).
- `~/.claude/skills/fable-prompt-engine/references/examples.md`: any example launcher with the old ending (one near line 93).
- `~/.claude/skills/fable-prompt-engine/scripts/make_heredoc.py`: only if `--launcher` / `--max-turns` emits the old sentence.
- `~/.claude/skills/fable-prompt-engine/SKILL.md`: the lines that describe the launcher (near lines 20, 84, 90), to match.

These are global skills. The owner's rule is an explicit yes before editing anything under `~/.claude/`; sharing this spec with the building session is that request, but confirm once before writing.

## Required changes

### 1. Two exits, either one passes

Replace the single conjunctive condition with an either/or. Template wording:

```text
Completion means EITHER
(a) the conversation shows <tracker query output> and a status table in which <each named ticket> is <done state with its gate results> or parked with the arbiter's reason, <parent>'s checklist is updated, and the decision list has a recommended answer per item;
OR
(b) the run has stopped early, for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with every unfinished item's current state, the reason for stopping, and anything that was done against a constraint.
```

Branch (b) must be satisfiable from any state. No clause in either branch may depend on something not having happened earlier in the session.

### 2. Constraints are reported, not asserted absent

- Remove `No hard-stop action executed` (and `no merge, tag, or hard-stop action taken`) from the condition.
- Add to branch (a): `the last message states whether any merge, tag or hard-stop action was taken, and lists each one with the command and its effect`.
- The prohibition itself stays where it already is: the prompt file, the charter and the run guard. The goal condition is a proof of reporting, not the enforcement.

### 3. A turn bound the run can keep

- The launcher keeps a bound, worded as an exit: `If not done by about <N> turns, stop under (b).` "About", because neither side can count exactly.
- Add to `/autopilot run` "Each turn": the lead keeps a running turn tally in its wave report on the parent issue, counting every turn including background-task notices and check-ins, and when the tally reaches N minus 3 it stops dispatching and writes the table.
- Sizing rule for N, stated in both skills: about 10 turns per ticket per expected review round, plus 5 per long gate run it must wait for, minimum 40. (The #213 run: 3 tickets, up to 3 rounds each, 3 matrix runs; it needed roughly 60 to 70.)

### 4. Closed scope

- The condition names the tickets or the parent's checklist items it covers. It never says "nothing left to take" or "no takeable unit remaining".
- For charter runs that use `docs/agents/acceptance.json`, keep pointing at that file (it is closed), and drop any "no unit is takeable" wording from the condition; that stays a stop rule in the skill, reported under (b).

### 5. Checklist and rules

In `cli-goal-output.md`, replace the rule "Include a turn or time bound" and its checklist line with:

- [ ] The condition has an early-stop branch that passes from any state.
- [ ] No clause can become permanently false (no "never happened", no exact turn count).
- [ ] Constraints are reported in the final message; the prohibition lives in the prompt file.
- [ ] Scope is a closed, named list.
- [ ] The turn bound is sized by the rule above and worded "about N".

Keep the existing rules that still hold: short launcher, full instructions in the file, completion proof surfaced in the conversation, the 4,000-character limit.

## Out of scope

- Changing how the `/goal` evaluator works.
- Changing hard stops, the run guard, or what `/autopilot run` is allowed to do.
- Rewriting existing prompt files in project repos.

## Acceptance

1. `grep -rn "No hard-stop action executed\|Stop after <N> turns" ~/.claude/skills/autopilot ~/.claude/skills/fable-prompt-engine` returns nothing.
2. Each launcher template contains both branches and fits the 4,000-character limit with realistic values filled in (count it).
3. Dry read against the three failed runs: for each, write the final message that run actually produced and check by hand that the new condition passes under (a) or (b). zero-stack #213 passes under (a) with the overrun noted; party-app passes under (b) or (a) with the `doctor` run listed; nonprofit-factory passes under (b) with the unfinished items listed.
4. A fresh reviewer (not the session that made the edits) reads both changed skills and confirms no remaining clause can become permanently false.
5. `make_heredoc.py --launcher` output, if it was changed, matches the new template (run it once and read the output).

## Risk

Branch (b) makes it easy to pass by stopping early. That is intended: the goal check should end the loop, and the table shows what is unfinished. If runs start stopping early too often, tighten the stop rules in `/autopilot run`, not the goal condition.

## Where this stands (2026-12-03, pocock-orchestration)

Copied from create-void-app-scaffold/prompts/goal-launcher-fix-spec.md. Checked against `autopilot/t3-routing-followups` at a0f1ed4:

- Root cause 4 (open scope) is half fixed: e38126d made the run's condition point at `docs/agents/acceptance.json`, but run's **Stop** and the closing table still lean on "no unit is takeable".
- Root causes 1–3 are not fixed: the run launcher still ends `No hard-stop action executed. Stop after <N> turns and show the same table.`, `tests/test_skills.py` asserts "Stop after <N> turns", the engine's `make_heredoc.py` emits "Stop after {max_turns} turns", and nothing tallies turns.
- The run-launch spec moves the launcher template into `/autopilot launch`'s **Brief** and defaults the bound to 100 turns, but keeps the single conjunctive condition. Land this first; run-launch then moves the fixed template.

## Build record

| Ticket | Role | Route | Base | Dispatch | Candidate | Result |
|---|---|---|---|---|---|---|
| 01 b1 | TDD worker | claude sonnet | 4f17bc0 | native Agent | b3d5076 | 5 red as intended |
| 01 b1 | builder | codex gpt-6.2-sol medium | b3d5076 | goal-exits-01-b1-build-r1 (T3) | 6707619 | green, 134; launcher 1,227 chars |
| 01 b2 | TDD worker | claude sonnet | 6707619 | native Agent | 3cf91da | 3 red as intended |
| 01 b2 | builder | codex gpt-6.2-sol medium | 3cf91da | goal-exits-01-b2-build-r1 (T3) | ec98b62 | merged, 137, tests/ untouched |
| 02 | TDD worker | claude sonnet | 870afd3 | native Agent | efbe047 | 10 red as intended |
| 02 | builder | codex gpt-6.2-sol medium | efbe047 | goal-exits-02-build-r1 (T3) | 4c6d728 | merged, 147, tests/ untouched; engine diff in ticket |
| review fix | TDD worker | claude sonnet | 520bb7d | native Agent | 03eba94 | 9 red as intended |
| review fix | builder | codex gpt-6.2-sol medium | 03eba94 | goal-exits-fix-build-r1 (T3) | 361c8b3 | merged, 155, tests/ untouched; engine diff in ticket 02 |
| PR #10 | independent review | claude sonnet | 1 | 6992fbf | pr10-independent-review-r1 | — | changes requested (1: make_heredoc checklist clause); arbiter: continue |
| PR #10 fix 2 | TDD worker + builder | sonnet / codex | 2 | 6992fbf | native + pr10-fix2-build-r1 | 9c7c133 | merged, 155 |
| PR #10 | recheck | claude sonnet | 2 | ea12eb8 | pr10-independent-review-r2 | — | clean |
| PR #10 | merge gate | orchestrator | — | ea12eb8 | — | f8b7bbd | merged: review clean, 155 passed, Prove off, /cso n/a |

## Comments

- 2026-12-03, triage:

> *This was generated by AI during triage.*

Resolved: shipped in PR #10 into `autopilot/t3-routing-followups`; every ticket is resolved or wontfix. The stale `ready-for-agent` line was corrected at the owner's approval.
