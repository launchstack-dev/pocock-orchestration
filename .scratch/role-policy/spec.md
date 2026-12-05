# Spec — One role policy, two harness adapters

**Status:** resolved via PR #9

Source: architecture review candidate 1 (`role-policy`), planned 2026-12-03 at HEAD
`e38126d` with `/autopilot plan --auto-grill` (Pocock and gstack only; pstack not used).

## Problem Statement

The owner wants to know, from one place, which model runs each kind of delegated
work, when that work escalates, and what gets an independent review. Today the
answer is spread over four places that already disagree:

- **Who runs a role.** The autopilot skill's Models table puts the independent review
  on Opus and says to keep it there because it gates the merge. The machine routes
  file (`~/.config/autopilot/routes.md`, saved 2026-12-02, after the table's
  2026-11-07 date) runs it on Sonnet. Run step 3 says a build unit takes "`sonnet`
  from the Models table"; the routes file builds on Codex. Run step 6 (added in
  `e38126d`) hardcodes "a fresh `opus` subagent", while the T3 guide sends the same
  check to the independent code review route.
- **How a role escalates.** The Models section escalates at attempt 3 (matching the
  T3 guide and ADR-0001). Run step 3 retries a blocked unit once, "one model up",
  and parks it after the second failure.
- **Review granularity.** `/autopilot build` reviews once per PR (step 9, a separate
  `claude -p` session). ADR-0001 and the T3 guide review every ticket candidate, then
  integration edits, then apply the PR merge gate.
- **TDD.** The T3 guide (and ADR-0001) split each ticket into a builder and a TDD
  worker. `implement-spec`'s implementer runs `tdd` itself, and the Claude path does
  that.
- **Pass-throughs.** README's Models section restates the table, and README's
  opening still says autopilot adds "only three rules" though the skill lists six.

The skill's opening paragraph on T3 settles none of this. It only says that the T3
guide takes precedence over "the Claude-specific launch commands and Models table"
when T3 is available. So the same run behaves differently depending on the harness,
and a model change has to be made in two files that nobody keeps in sync.

## Solution

One **role policy** module, stated once in the autopilot skill's new `## Roles`
section and independent of the harness. Every step that delegates names a **role**,
never a model. The policy owns:

- the roles;
- the order a route is resolved in;
- attempt counting and escalation;
- review duties;
- what each handoff must record.

The routes file is the **only model table**, and both harnesses read it.

The harness is a seam with two adapters:

- **Claude native** (Agent tool with `model`, `claude -p --model`): resolves a route
  to the first Claude target in the route's order. A short paragraph in `## Roles`
  holds it.
- **T3** (`delegate_task`): resolves the route against `orchestrator_capabilities`.
  This is the T3 guide, stripped back to T3 mechanics.

The Models table becomes the seed that setup writes into the routes file on a
machine that has none. `--builder` and `--judge` stay as shorthand for run
overrides of routes.

## User Stories

1. As the owner, I want one file to name the model for each role, so that changing a model is one edit.
2. As the owner, I want `/autopilot build` in plain Claude Code and in T3 to use the same routes, so that a run behaves the same whichever harness starts it.
3. As the owner, I want the skill text to name roles, not models, so that a model upgrade never needs a skill edit.
4. As the owner, I want a machine without a routes file to still run with sensible defaults, so that a fresh install works before I've chosen models.
5. As the owner, I want setup to write those defaults into the routes file, so that I can then change them with `/autopilot routes set`.
6. As the owner, I want `--builder opus` and `--judge sonnet` to keep working, so that the flags I already use mean what they meant.
7. As the owner, I want those flags to show up as run overrides in `/autopilot routes show`, so that I can see what a run actually used.
8. As the run lead, I want a single escalation rule (fresh retry on the same route at attempt 2, the escalation route at attempt 3, park after that), so that tickets, fixes and whole units escalate alike.
9. As the run lead, I want a quota or token limit to move to the next availability fallback without counting as an attempt, so that a provider outage doesn't burn escalation.
10. As the run lead, I want an expected red test during TDD not to count as a failed attempt, so that test-first work isn't escalated for doing its job.
11. As the run lead, I want attempt counts and routes recorded on the tracker parent at each handoff, so that escalation survives compaction and a replacement orchestrator.
12. As the run lead, I want the closing acceptance check (run step 6) to run on a named role, so that it follows my review route like the other judges.
13. As a builder or reviewer delegate, I want my brief to name my role and resolved route, so that the report can say which model ran each attempt.
14. As the owner, I want one review granularity in both harnesses, so that the merge gate means the same thing everywhere.
15. As the owner, I want one TDD rule for the implementation session, so that the T3 path doesn't pay for a second agent the Claude path never needed.
16. As the owner, I want a route that names no Claude target to still run under Claude native, on the session's model and named in the report, so that a Codex-only role doesn't stall an unattended run.
17. As the owner, I want `/autopilot routes` to work without T3, checked against the Claude models the Agent tool accepts, so that I can edit routes from either harness.
18. As the owner, I want pstack's own model file left alone and only referenced for pstack's internal roles, so that this change doesn't depend on pstack.
19. As a maintainer, I want a test that fails when a model name appears outside the seed table and the flag definitions, so that a stray "fresh `opus` subagent" can't come back.
20. As a maintainer, I want a test that fails when the role policy names a role the seed table doesn't cover, so that the two lists can't drift.
21. As a reader of the README, I want it to point at the skill and the routes file instead of restating them, so that it can't go stale again.

## Implementation Decisions

### The module: the role policy (`## Roles` in the autopilot skill)

Its **interface**, meaning everything a calling step must know:

- **Name a role, not a model.** Every delegating step names one role:
  - **orchestrator:** the session's own model; `/autopilot run` starts on Fable.
  - **planner:** the red team and design and planning stages inherit it.
  - **builder:** implementers, mergers, and the TDD worker until D2 lands.
  - **fixer**
  - **independent code review:** `/cso`, the two review axes inside `code-review`, and the run's closing acceptance check inherit it.
  - **heavy-review**
  - **arbiter:** includes the panel arbiter.
  - **triage:** ticket weighting inherits it.
  - **retrospective**
  - **small read-only tasks**
- **Steps with no role.** A step without a role runs in the session that reaches it,
  for example `/design-review` and attended `plan`.
- **Stage routes.** Finer stage routes stay in the T3 guide's stage table. They are
  inheritance rules, and only a delegate reads them.
- **Resolution order, read at each dispatch:**
  1. the machine routes file;
  2. the repo's role overrides (`docs/agents/autopilot-routes.md`);
  3. run overrides (`--builder`, `--judge`, `routes set … for this run`).

  Inherited values never go into repo files.
- **Attempts:**
  - Count completed failures per ticket (builder), per PR (fixer) and per run unit (the unit's role).
  - Attempt 2 runs on the same route in a fresh delegate that gets the failure evidence.
  - Attempt 3 runs on the role's escalation route, or the same route if the role has none.
  - A ticket or unit parks after attempt 3 fails. A fixer goes on until the arbiter's five-fixer cap. The cap stays stated in the arbiter's section and is referenced, not restated.
  - A failed attempt is an implementer that reports blocked or leaves tests red, a fixer round whose proof, review or security check still fails, or a unit that comes back blocked or "infeasible".
  - An expected red test during TDD is progress.
  - A hard quota, token or runtime limit moves to the next availability fallback within the same attempt.
- **Review duties:** pending owner D1. The recommended rule follows ADR-0001: every ticket candidate gets an independent review against its base before it merges to integration; the PR gets one independent review that covers integration edits; then the merge gate. Heavy tickets go to heavy-review.
- **Record:** before each dispatch, put the ticket, unit or PR, its role, resolved route, attempt number and base SHA on the tracker parent; at return, add the candidate and verified SHAs and the evidence. The T3 adapter adds its own IDs.
- **Run overrides:**
  - `--builder <m>` sets the builder and fixer routes and their escalation route to `<m>` for this run, so there is no escalation.
  - `--judge <m>` sets the arbiter and independent code review routes for this run.
  - Under T3, the shorthand resolves through the T3 guide's shorthand rule.
  - The build report names any flag that changed a route.
- **pstack's internal roles** keep `~/.claude/rules/pstack-models.md`. The policy only names that file as their source and is unchanged otherwise.

Its **implementation** sits behind that interface: the role list, the escalation and
park rule, the resolution order, and the two adapters.

### The seam: harness, two adapters

Two adapters vary across it, so the seam is real. It already exists implicitly as the
skill's T3 precedence clause; this change names it and makes it the only place where
the harnesses differ.

- **Claude-native adapter** (one paragraph in `## Roles`):
  - **Dispatch:** the Agent tool with `model`. The independent PR review uses `claude -p --model`.
  - **Resolve:** take the first Claude target in the route's order (primary, then availability fallbacks). An alias such as `opus` is fine.
  - **No Claude target:** run on the session's model and name the gap in the report.
  - **No routes file, or one that can't be read:** use the seed table and say so in the report.
  - **Availability fallback:** the next Claude target.
- **T3 adapter** (the T3 guide):
  - capability discovery and exact `providerInstanceId`, model and option IDs;
  - `delegate_task` briefs, isolation and worktrees;
  - the T3 record IDs (task ID, thread link, `clientRequestId`);
  - "a wait timeout leaves the child attached" and confirming termination before replacing a writer;
  - the route editor;
  - the stage table;
  - cleanup.

  The neutral rules it restates today move to `## Roles`: the resolution order, the
  retry and escalation counts, the review duty rule and the record's neutral fields.

### One model table

- The routes file is the only table read at runtime.
- The `## Models` section is deleted. Its content becomes a **seed table** in
  `/autopilot setup` step 0, which setup writes as a new "Routes, once per machine"
  bullet when the routes file is missing. That is the same pattern as the
  `## Skill routing` block that setup writes from a template.
- **Format:** the seed uses the routes file's own format and row names, with Claude
  aliases:

  | Rows | Seed |
  |---|---|
  | Planner, heavy-review, arbiter | opus |
  | Independent code review | opus |
  | Builder, TDD worker, fixer | sonnet |
  | Triage | sonnet |
  | Retrospective | sonnet |
  | Small read-only tasks | haiku |
  | Builder and fixer attempt three | opus |

- **T3 setup** turns the aliases into exact IDs (the T3 guide's rule).
- **The existing routes file wins.** On this machine that means Claude-native
  independent review moves from Opus to Sonnet. See D3.

### Callers repointed (all in the autopilot skill)

| Caller | Change |
|---|---|
| T3 precedence clause | becomes "the T3 guide is the T3 adapter for `## Roles`" |
| `/autopilot routes` | adds one line for Claude-native validation against the Agent tool's models |
| Build step 9 | independent code review route, via `claude -p --model` |
| Build step 10 (`/cso`) | its route |
| Arbiter | arbiter route |
| Run step 3 | the unit's role; its retry bullet becomes "attempts follow `## Roles`" |
| Run step 6 | independent code review route |

"Run `build` from a Sonnet session" and "the two reviews are the knob" are dropped:
the routes file is now the knob.

### Pass-throughs deleted

- **README:**
  - its Models section;
  - its "The rules autopilot adds" section, which restates the arbiter and the merge gate;
  - the "only three rules" sentence, which becomes a pointer to the skill's list of its own rules;
  - the `--builder` and `--judge` bullets, which become one line each: "run override of the builder or judge routes; see `/autopilot routes`".
- **T3 guide:** the run-step-6 route line goes, because the step now names its role.

### Self-accepted grilling answers

None of these creates a seam, deletes a command or flag, or contradicts ADR-0001 or
the CLAUDE.md rule.

- **The seed uses aliases, not versioned IDs.** A skill file outlives model versions.
- **Units count attempts like tickets (3, not 2).** This matches ADR-0001 ¶9; one rule.
- **Tickets park after attempt 3 fails.** This is what T3's "park exhausted routes" means. Today Claude-native implementers have no stated bound.
- **The closing acceptance check runs on the independent code review route.** This matches the T3 guide today.
- **The route editor stays in the T3 guide,** plus one Claude-validation line. Moving it would mean a large prose move for no behaviour change.
- **pstack's model file is untouched,** because pstack isn't needed now.
- **ADR-0001's routes paragraph gains one sentence** ("the routes file is the only model table; both harnesses resolve the same routes"). No new ADR: the change isn't hard to reverse.

### Decision list (pending owner; planning assumed each recommendation)

**D0 — Name the harness seam** (it creates a new seam).

- **Recommended:** yes. The skill's `## Roles` section holds the policy and the Claude adapter, the T3 guide is the T3 adapter, and the routes file is read by both.
- **Reason:** the seam already exists as the precedence clause, with two adapters varying across it. Naming it deletes the second model table.

**D1 — Review granularity** (Claude native would contradict ADR-0001 unless changed; following ADR-0001 adds a rule beyond `implement-spec`'s own review).

- **Recommended:** follow ADR-0001 in both adapters. Every ticket candidate gets a fresh independent review against its base before its merger runs. The PR keeps one independent review, which covers integration edits, before the merge gate.
- **Reason:** it's the accepted ADR (2026-12-02) and what T3 already does; the alternative reverses it.
- **Cost:** one extra fresh review per ticket on the Claude path.
- **Alternative:** one review per PR everywhere, with per-ticket review for Heavy tickets only. That amends ADR-0001 ¶4 and the T3 guide.

**D2 — The TDD worker split** (contradicts ADR-0001 ¶2–3).

- **Recommended:** drop the separate TDD worker. The implementation session follows `implement-spec`'s implementer step (`tdd`, red before green) in both adapters, and ADR-0001 is amended.
- **Reason:** `tdd` already requires a failing test before any code; the split adds a handoff per behaviour and exists only on the T3 path.

**Owner (2026-12-03):** reversed; see ticket 04.

**D3 — The independent-review model on this machine** (owner config, flagged because it changes who gates merges).

- **Recommended:** the routes file wins, so the review runs on Sonnet. That is your 2026-12-02 choice, which is newer than the table's "keep it on Opus".
- **To keep Opus:** `/autopilot routes set independent code review to opus globally`.

### Dependencies on other candidates

- **Depends on candidate 6 (`named-steps`):**
  - This spec repoints "run step 3 / step 6" and the T3 guide's "step 6 of `/autopilot run`". If named-steps lands first, use the section names.
  - Both change the same two Models tests in `tests/test_skills.py` and the README options list. Land them in either order, but rebase the second.
  - `--effort` (theirs) sits beside `--builder` and `--judge` in the argument hint.
- **Depends on candidate 2 (`ask-module`):** the five-fixer cap and "park on the decision list" stay owned by the arbiter's section and the decision-list format. This spec only references them.
- **Depends on candidate 4 (`acceptance-runner`):** run step 6's closing check gets a role here. If candidate 4 moves that check into its runner, the role goes with it.
- **Touches candidate 3 (`hard-stops`) only by leaving it alone:** the T3 guide's unattended hard-stop coverage line stays and belongs to candidate 3.

## Testing Decisions

- **The interface is the test surface.**
  - **Model names:** the autopilot skill names a model (`opus`, `sonnet`, `haiku`, `claude-…`, `gpt-…`) only in the frontmatter argument hint, the setup seed table, the `--builder`/`--judge` definitions and the `/autopilot routes` plain-language example. The T3 guide names none.
  - **Seed covers roles:** every role the `## Roles` section names appears in a seed-table row or is declared as inheriting one.
- **Prior art:** `tests/test_skills.py` splits the skill text by section, as in `section()` and the `## Models` splits. The two tests that assert phrases in `## Models` (`test_models_are_assigned_per_delegation`, `test_builders_escalate_and_can_be_overridden`) are replaced by the two consistency tests above, not kept alongside them.
- **Each new test must fail first:** against today's skill text, because "fresh `opus` subagent" is in run step 6. Mutation check: put the string back, see red, restore from a scratchpad backup.
- **No runtime boundary:** routes resolution is prose an agent follows. The end-to-end proof is a dry read: run `/autopilot routes show` in a plain Claude session on this machine, and confirm it prints the Claude-resolved target for each role from the routes file (builder resolves to Sonnet through the fallback column).
- `python3 -m pytest -q` stays green (76 passed at planning time).

## Out of Scope

- Moving the route editor or the stage table out of the T3 guide.
- Any change to the pstack model file, or to pstack's steps (`interrogate`, `blast-radius`, `show-me-your-work`).
- Editing the machine routes file. D3's outcome is a `routes set` the owner runs.
- Folding `--effort` into ticket weight (candidate 6).
- Hard-stop enforcement (candidate 3) and the decision-list format (candidate 2).

## Further Notes

Net prose falls:

- **Removed:** about 24 lines of `## Models`, about 20 README lines, and about 8 T3-guide lines.
- **Added:** about 15 lines of `## Roles` and an 11-line seed table.

There is no new script.

## Glossary and ADR proposals

**Glossary terms** (`GLOSSARY.md`, no implementation detail):

- **Role:** a kind of delegated work in a run (planner, builder, fixer, reviewer, arbiter, …) that a role route is chosen for.
- **Attempt:** one completed try at a ticket, a PR fix or a run unit. Failed attempts drive escalation; an expected red test does not count.
- **Escalation route:** the stronger route a role's third attempt runs on.
- **Availability fallback:** the next authorized route when the chosen one can't run (quota, limit, missing harness). It does not count as an attempt.

**ADR changes:**

- **ADR-0001 ¶8:** add "The machine routes file is the only model table; Claude-native and T3 dispatch resolve the same routes."
- **If D2 is accepted:** rewrite ¶2–3 to "The implementation session builds each behaviour test-first with `tdd`".
- **If D1's alternative is chosen:** amend ¶4.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list except D2, which the owner reversed (decision C): the separate TDD worker stays, on its own route (ticket 04 `wontfix`, ticket 05). Items marked `(pending owner)` are settled as recommended.

## Build record

| Ticket | Role | Route | Base | Dispatch | Candidate | Result |
|---|---|---|---|---|---|---|
| 01 b1 | TDD worker | claude sonnet | a73cf15 | native Agent | e45d223 | 3 red as intended |
| 01 b1 | builder | codex gpt-6.2-sol medium | e45d223 | role-policy-01-b1-build-r1 (T3) | 689d382 | green, 130, tests/ untouched |
| 01 b2 | TDD worker | claude sonnet | 689d382 | native Agent | 4e84683 | green at HEAD; mutation red |
| 01 b3 | TDD worker | claude sonnet | 4e84683 | native Agent | ea0f6ef | 6 red as intended |
| 01 b3 | builder | codex gpt-6.2-sol medium | ea0f6ef | role-policy-01-b3-build-r1 (T3) | 0ca1fb7 | merged, 137, tests/ untouched |
| 02 | TDD worker | claude sonnet | 14d850d | native Agent | c5c25e1 | 3 red as intended |
| 02 | builder | codex gpt-6.2-sol medium | c5c25e1 | role-policy-02-build-r1 (T3) | bd81ffa | merged, 140, tests/ untouched |
| 03 | TDD worker | claude sonnet | c386f16 | native Agent | a58ca7e | 3 red as intended |
| 03 | builder | codex gpt-6.2-sol medium | a58ca7e | role-policy-03-build-r1 (T3) | 273e557 | merged, 144, tests/ untouched |
| 05 | TDD worker | claude sonnet | e346c83 | native Agent | b71e015 | 6 red as intended |
| 05 | builder | codex gpt-6.2-sol medium | b71e015 | role-policy-05-build-r1 (T3) | 53f9130 | merged, 150, tests/ untouched |
| review fix | TDD worker | claude sonnet | 1d47e34 | native Agent | 7c58b58 | 6 red as intended; fable added to the scan |
| review fix | builder | codex gpt-6.2-sol medium | 7c58b58 | role-policy-fix-build-r1 (T3) | 00c026c | merged, 156, tests/ untouched |
| round 6 (owner-approved past cap) | orchestrator | session | 5eb0af6 + t3 09bab62 | direct | 92df0b9 | merged goal-exits in; restored run's no-questions brief rule (test-first); 187 passed |
| recheck r6 | independent code review | claude claude-sonnet-5-5 | 5eb0af6 | pr9-recheck-r6-92df0b9 (T3) | 92df0b9 | CLEAN; PR #9 merged as 8c4ef72 |

## Comments

- 2026-12-03, triage:

> *This was generated by AI during triage.*

Resolved: shipped in PR #9 into `autopilot/t3-routing-followups`; every ticket is resolved or wontfix. The stale `ready-for-agent` line was corrected at the owner's approval.
