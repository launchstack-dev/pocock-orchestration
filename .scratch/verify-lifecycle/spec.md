# Spec: `/autopilot verify` owns the verify-skill lifecycle

Status: resolved via PR #8

Source: architecture review candidate 5 (`verify-lifecycle`), planned with
`/autopilot plan --auto-grill` from HEAD e38126d, Pocock and gstack skills only.

## Problem Statement

The owner wants the verify skill to cost nothing unless they ask for runtime
proof. Today "no verify skill → create it; stale → refresh it" is written in
four places in `skills/autopilot/SKILL.md`: setup step 3, build's verify-skill
check and stale check, `/autopilot verify`, and harden step 11. Run step 2 adds
a fifth caller ("harden step 11 (verify map)") and run step 4 a sixth (the
"stale verify map" question).

- **Three different rules for where the commit lands:** setup's draft PR,
  build's "first commit of the integration branch", verify's own branch and
  draft PR, harden's "one PR of corrections".
- **The staleness rule (3+ days or 10+ commits) lives only in build.** README
  restates it.
- **`/autopilot verify` is a pass-through** to pstack's
  `create-verification-skill` / `maintain-verification-skill`. Delete it and no
  complexity reappears in callers, because each caller already restates the
  whole rule.
- **pstack spend with no consumer.** Only Prove (build step 8) runs the verify
  skill, and Prove is off unless `--prove` (owner, 2026-11-04). `/autopilot run`
  never passes `--prove`, yet run step 2 triggers harden step 11 every 3 merged
  PRs, which drives every feature live with `maintain-verification-skill` in
  any repo that has a verify skill. Since e38126d the acceptance checks are the
  run's end-to-end test, so that refresh buys nothing in a run.
- **Two "first commits".** `plan --auto` puts the plan's files on
  `plan/<spec-slug>` as the integration branch's first commit; build says a new
  verify skill is "its first commit". Both cannot hold.

## Solution

`/autopilot verify` becomes the one module that knows what the verify skill is,
when it is stale, how it is created or refreshed, what a failure means and where
the commit lands. Its owner-facing interface does not change:
`/autopilot verify [repo]`. Setup (with `--prove`) and build's preflight (with
`--prove`) call it and say nothing else about the lifecycle. Harden and run stop
refreshing the skill (pending owner, decision 1): build's own up-front call
already refreshes a stale skill before any proof that would use it.

## User Stories

1. As the owner, I want the verify skill touched only when I pass `--prove` or run `/autopilot verify`, so that a default build or run spends no pstack tokens on a map nothing uses.
2. As the owner, I want `/autopilot verify` to keep its name and arguments, so that my habits and the help table still work.
3. As the owner running `/autopilot verify` by hand after the app changed, I want it to refresh the skill whatever its age, so that I get a current map when I know one is due.
4. As the owner, I want a `--prove` build to refresh a stale skill without asking, so that `--prove` is my one consent to proof's token cost.
5. As the owner, I want a missing verify skill announced as the first thing I see (and as a push notification when possible) before a `--prove` build starts, so that a long create step never surprises me.
6. As the owner, I want a create that cannot succeed (no dev environment, a missing secret) to stop the build before any work and name what is missing, so that I fix the cause once.
7. As the owner, I want a refresh that ends blocked to fall back to the current skill and say so in the report, so that one flaky screen doesn't stop a build.
8. As the owner, I want a product regression found during a refresh reported to me and never patched into the skill, so that the map never learns a bug.
9. As the build lead, I want the verify commit to land on the spec's integration branch before any ticket lands, so that the independent review sees it and the plan's own first commit still holds.
10. As the setup runner, I want setup's verify commit to land in the `chore: autopilot setup` branch, so that setup still opens one draft PR.
11. As a maintainer of this repo, I want the staleness rule written once and tested once, so that changing "3 days / 10 commits" is a one-line edit.
12. As a maintainer, I want only `/autopilot verify` to name `create-verification-skill` and `maintain-verification-skill`, so that a pstack rename breaks one section.
13. As the owner reading README, I want the Proof section to say who owns the verify skill in one place, so that I don't reconcile four descriptions.
14. As a run lead, I want no "stale verify map" question in my mid-run list, so that the charter never has to answer a question about a feature the run doesn't use.

## Implementation Decisions

Design vocabulary from `codebase-design`.

- **Module:** the `/autopilot verify` section of the autopilot skill. It is
  deepened, not new: no new seam, no new script, no new flag.
- **Interface** (what a caller must know):
  - Call it before work starts, never part-way through a build or run, because
    it starts and stops the app's dev processes.
  - It commits on the branch the caller is on. Called directly, it makes its own
    branch and pushes a draft PR.
  - A failed create means "stop before any work"; a blocked refresh means "go on
    with the current skill and report it".
  - Called directly it always refreshes; called from setup or build it acts only
    when the skill is missing or stale.
- **Implementation** (hidden behind the interface): where a verify skill lives
  (`.claude/skills/` or `.cursor/skills/`, any `verify-*`, each one checked when
  there are several); the staleness rule (the last commit touching the skill
  directory is 3 or more days old, or 10 or more commits behind the base HEAD; a
  skill never committed counts as stale); the announcement; which pstack skill
  runs; the product-regression rule.
- **Callers (adapters of one interface, two real ones):** setup step 3 (only
  with `--prove`) and build's verify-skill check (only with `--prove`). Build
  checks out or creates the spec's integration branch first, then calls verify
  there; `implement-spec` uses that branch.
- **Removed callers (pending owner, decision 1):** harden step 11 is deleted;
  run step 2's every-3-merged-PRs trigger keeps harden's `reflect`/`correct`
  half only; run step 4 drops "stale verify map" from its list.
- **Removed question:** build's stale-map AskUserQuestion. Its recommended
  answer was always "refresh", and `--prove` is already the owner's consent.
- **Unchanged:** Prove (build step 8) still runs `verify-<app>` and never
  refreshes it; the build report still lists verify skills built and proofs that
  could not run; the help-table row for `/autopilot verify`; `--prove`; the
  routing block's Proof line; T3.md's `verify-app` route row.
- **Leverage and locality:** two callers learn one sentence instead of a
  13-line procedure; a pstack rename, a new threshold or a new failure rule is
  one edit in one section. Net prose shrinks (build preflight ~13 lines → ~3,
  harden −1 step, verify ~1 → ~8 lines).

## Testing Decisions

- Tests read `SKILL.md` as text, as every existing test in `tests/test_skills.py`
  does (prior art: `section()`, `test_verify_subcommand_creates_or_refreshes`,
  `test_verify_map_refresh_only_up_front_or_in_harden`). Assert where a rule
  lives, not its exact wording.
- One test for the staleness rule: "3 or more days" and "10 or more commits"
  appear in the verify section and nowhere else in `SKILL.md`.
- One test for locality: `create-verification-skill` and
  `maintain-verification-skill` appear only in the verify section (setup step
  0's `setup-pstack` note may name the skill only by "step 7").
- One test that setup and build's preflight both call `/autopilot verify`, and
  build's call stays between the setup check and the ticket-graph check (the
  existing ordering tests keep doing this).
- One test that harden and run do not name the verify map (decision 1).
- `test_verify_map_refresh_only_up_front_or_in_harden` is replaced by the tests
  above; every other existing test keeps passing unchanged.
- No deployed-environment boundaries: this is prose plus pytest.

## Eng review (gstack `/plan-eng-review`, applied by the planner, not persisted)

- **Scope challenge.** Smallest change that fixes the duplication without
  deleting owner-facing commands: consolidate into the existing verify section
  and delete two callers. The full removal (decision 1, option a) is smaller
  still but deletes a command and a flag, so it is the owner's call.
- **Architecture.** No new seam, no script. The one interface variation (direct
  call always refreshes) is real: the help table sends the owner there exactly
  when they know the app changed.
- **Edge cases covered:** several `verify-*` skills (each checked); a skill
  under `.cursor/skills/`; a skill never committed (stale); `plan/<spec-slug>`
  already exists (verify commits on it after the plan's commit); create fails
  (stop before work); refresh blocked (go on, report); product regression found
  (report, never patch).
- **Inconsistency fixed:** "first commit of the integration branch" becomes
  "before any ticket lands", which agrees with `plan --auto`.
- **Not covered, out of scope:** harden step 12 (`reflect`, `correct`) and
  build's `show-me-your-work` / `ketchup` are also pstack; see Further Notes.

## Out of Scope

- Removing Prove, `blast-radius`, `--prove` or `/autopilot verify` (decision 1,
  option a, only if the owner picks it).
- Harden's `reflect`/`correct` and other pstack calls outside the verify skill.
- T3 route rows for `create-verification-skill` / `maintain-verification-skill`.
- The Effort table and step numbering (candidate 6).

## Glossary and ADR proposals

- **Verify skill** (GLOSSARY.md): the repo's pstack-built `verify-<app>` skill
  and its feature map, run only by Prove and owned by `/autopilot verify`.
  _Avoid_: proof map, verify map.
- **Stale** (GLOSSARY.md, under Verify skill): the last commit touching the
  skill is 3 or more days old or 10 or more commits behind the base HEAD.
- **ADR-0002 draft, "The verify skill is maintained only for Prove":** the
  verify skill is created and refreshed only by `/autopilot verify`, called
  directly or by setup and build under `--prove`. Harden and `/autopilot run`
  do not refresh it, because nothing but Prove reads it, Prove is off by
  default (2026-11-04), and the acceptance checks are the run's end-to-end test
  (e38126d). Written so a later review doesn't re-add a harden refresh.

## Dependencies on other candidates

- Depends on candidate 6 (`named-steps`): run step 2 cites "harden step 11",
  and the tests anchor on "6. **Build.**". This spec deletes harden step 11 and
  cites harden by name; whichever lands second rebases its anchors.
- Depends on candidate 2 (`ask-module`): build's stale-map question and run
  step 4's "stale verify map" entry go away here, so the Ask module should not
  catalogue them.
- No dependency on candidates 1, 3, 4. Candidate 4's acceptance runner is not
  needed: the decision rests on the acceptance checks already in e38126d.

## Decision list

1. **(pending owner)** While pstack is out of scope, what happens to the
   verify-skill lifecycle?
   - a. Remove it: delete `/autopilot verify`, `--prove`, Prove, setup step 3,
     build's checks, harden step 11.
   - b. **Recommended:** keep it opt-in and owned by `/autopilot verify`, called
     only by `--prove` setup/build and by hand; delete harden step 11 and run's
     verify-map refresh.
   - c. Keep every caller and consolidate only (harden calls verify too).

   Recommend **b**: it removes the only default-path pstack spend (run's
   every-3-PRs map refresh) while keeping both owner-facing entry points, and
   it's smaller than c. Option a deletes a command and a flag the owner may want
   back once pstack returns.

Accepted by the planner (no new seam, no deleted command or flag, no ADR or
CLAUDE.md conflict): build's stale-map question is dropped (`--prove` is
consent); one commit rule ("the caller's branch, else own branch and draft
PR"); a direct call always refreshes; a blocked refresh goes on with the current
skill.

## Further Notes

- pstack is installed on this machine (0.15.36), so the pstack checks in
  `tests/test_skills.py` run rather than skip; `create-verification-skill` and
  `maintain-verification-skill` stay in `PSTACK_SKILLS`.
- Harden step 12 (`reflect`, `correct`), build's `show-me-your-work` and the
  report's `ketchup` are pstack too. No candidate owns them; flag to the owner
  if "no pstack right now" should reach them.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Build record

| Ticket | Role | Route | Round | Base | Dispatch | Candidate | Result |
|---|---|---|---|---|---|---|---|
| 01 b1 | TDD worker | claude sonnet (TDD worker route) | 1 | a0f1ed4 | native Agent | 807b1e2 | 3 red as intended |
| 01 b1 | builder | codex gpt-6.2-sol medium | 1 | 807b1e2 | verify-lifecycle-01-b1-build-r1 (T3) | 297eaab | green, 110 passed, tests/ untouched |
| 01 b2 | TDD worker | claude sonnet | 1 | 297eaab | native Agent | 8ffc5e3 | 1 red as intended |
| 01 b2 | builder | codex gpt-6.2-sol medium | 1 | 8ffc5e3 | verify-lifecycle-01-b2-build-r1 (T3) | ae9ab8f | merged, 112 passed, tests/ untouched |
| 02 b1 | TDD worker | claude sonnet | 1 | a1b958e | native Agent | d22b19c | 4 red as intended |
| 02 b1 | builder | codex gpt-6.2-sol medium | 1 | d22b19c | verify-lifecycle-02-b1-build-r1 (T3) | 6070157 | green, 115 passed, tests/ untouched |
| 02 b2 | TDD worker | claude sonnet | 1 | 6070157 | native Agent | 7d5c189 | 1 red as intended |
| 02 b2 | builder | codex gpt-6.2-sol medium | 1 | 7d5c189 | verify-lifecycle-02-b2-build-r1 (T3) | 4707391 | green, 116 passed, tests/ untouched |
| 02 b3 | TDD worker | claude sonnet | 1 | 4707391 | native Agent | ba69bf8 | 3 red as intended |
| 02 b3 | builder | codex gpt-6.2-sol medium | 1 | ba69bf8 | verify-lifecycle-02-b3-build-r1 (T3) | 914da96 | merged, 119 passed, tests/ untouched |
| review fix | TDD worker | claude sonnet | 1 | 484d44d | native Agent | f7d57a9 | tightened tests; 3 red as intended |
| review fix | builder | codex gpt-6.2-sol medium | 1 | f7d57a9 | verify-lifecycle-fix-build-r1 (T3) | 6514bc7 | merged, 124 passed, tests/ untouched |
| PR #8 | independent review | claude sonnet-5-5 high | 1 | a0f1ed4...fa1700f | pr8-independent-review-r1 (T3) | fa1700f | changes requested (7 findings) |
| PR #8 | arbiter | claude opus | 1 | fa1700f | native Agent | — | continue (round 2/5): fix 1–5, 7; reject build-side "goes on"; defer 6 to review-debt 20 |
| PR #8 fix 2 | TDD worker + builder | sonnet / codex | 2 | d6963ee | native + pr8-fix2-build-r1 | e7c2b04 | merged, 128 |
| PR #8 | recheck | claude sonnet | 2 | e7c2b04 | pr8-independent-review-r2 | — | changes requested (2); arbiter: continue, round 3 |
| PR #8 fix 3 | TDD worker + builder | sonnet / codex | 3 | e7c2b04 | native + pr8-fix3-build-r1 | a73cf15 | merged, 129 |
| PR #8 | recheck 2 | claude sonnet | 3 | a73cf15 | pr8-independent-review-r3 | — | code sound; 4 rules untested; arbiter: new scope → review-debt 21; parked |
| PR #8 | merge | owner yes | — | a73cf15 | — | b700151 | merged as is, owner-approved |

## Comments

- 2026-12-03, triage:

> *This was generated by AI during triage.*

Resolved: shipped in PR #8 into `autopilot/t3-routing-followups`; every ticket is resolved or wontfix. The stale `ready-for-agent` line was corrected at the owner's approval.
