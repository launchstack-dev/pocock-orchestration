# 01: `/autopilot verify` owns the verify-skill lifecycle, and build's preflight calls it

Status: resolved
Blocked by: None (can start immediately)
Weight: Standard (changes what a `--prove` build does: drops the stale-map question and moves the commit rule; prose and tests only, no money, auth or data model)

## Parent

`.scratch/verify-lifecycle/spec.md`

## What to build

Tracer bullet through the module and its main caller. `/autopilot verify` holds
the whole lifecycle: where a verify skill lives, the announcement for a missing
one, create, the staleness rule, refresh, failure handling, the
product-regression rule and the commit rule. Build's verify-skill check (only
with `--prove`) shrinks to: check out or create the spec's integration branch,
run `/autopilot verify` there before any build work. Its stale check and the
stale-map AskUserQuestion go away. A `--prove` build behaves as before except
that a stale skill is refreshed without asking and the verify commit lands
"before any ticket lands" rather than "first".

## Acceptance criteria

- [ ] The verify section states, once: location (`.claude/skills/` or `.cursor/skills/`, any `verify-*`, each checked); missing → announce first (plus a push notification when possible), build against the base branch with `/pstack:create-verification-skill`; stale = last commit touching the skill dir 3 or more days old or 10 or more commits behind the base HEAD, never committed counts as stale → refresh with `/pstack:maintain-verification-skill`; called directly → refresh whatever its age; runs only before work starts.
- [ ] Failure: a create that can't succeed makes the caller stop before any work and name what is missing; a refresh that ends blocked keeps the current skill and is reported; a product regression is reported, never patched into the skill.
- [ ] Commit: on the branch the caller is on; called directly, its own branch pushed as a draft PR.
- [ ] Build's preflight keeps the "verify-skill check" phrase and "only with `--prove`", calls `/autopilot verify`, and no longer names `create-verification-skill`, `maintain-verification-skill` or the staleness thresholds.
- [ ] README's `build` and `verify` rows and the Proof section say build calls `verify`, and the "3+ days or 10+ commits" wording appears only once, attributed to `verify`.
- [ ] Tests: the thresholds appear only in the verify section; build's section doesn't name either pstack verification skill; build's preflight names `/autopilot verify`. `test_verify_map_refresh_only_up_front_or_in_harden` is replaced; all other existing tests pass unchanged.
- [ ] `python3 -m pytest -q` passes (76 today), output pasted in the PR.

## Notes for the implementer

A draft of the verify section, about 8 lines, to trim, not to grow:

> **`/autopilot verify` — attended, or called by setup and build with `--prove`.**
> Owns the repo's verify skill. Only Prove uses it, so nothing else creates or
> refreshes it. It starts and stops the app's dev processes, so it runs only
> before work starts.
> 1. **Missing:** announce first ... build with `/pstack:create-verification-skill` ... can't build → caller stops before any work.
> 2. **Stale:** ... refresh with `/pstack:maintain-verification-skill`. Called directly, refresh whatever its age. Blocked → keep the current skill, say so.
> 3. **Commit** on the caller's branch; called directly, own branch and draft PR.

- `test_build_announces_a_missing_verify_skill_first`, the ordering tests and
  `test_prove_is_off_unless_flagged` anchor on "verify-skill check",
  "only with `--prove`" and "6. **Build.**"; keep those phrases.
- Setup step 0's "Skip its step 7" must stay (a test asserts it); ticket 02
  changes only its parenthesis.

## Comments

- Codex updated the README to show that `build --prove` calls `/autopilot verify` before build work and that `verify` owns creation and refresh. The staleness rule appears once, under Proof.
- 2026-12-03: merged in PR #8 (squash b700151 on autopilot/t3-routing-followups), owner-approved with review-debt 21 for four untested rules.
