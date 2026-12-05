# 04: Tests assert consistency and owner decisions, not sentences

Status: resolved

Blocked by: 02

Weight: Lite. Test-only change, driven by an explicit per-test disposition table.

## Parent

`.scratch/named-steps/spec.md` (Testing Decisions)

**What to build:** apply the disposition table to the skill suite. Merge the three build-ordering tests into one (**Setup check** < **Verify-skill check** < **Ticket-graph check** < **Build**). Delete `test_missing_setup_asks_then_runs_it`. Swap sentence assertions for the tokens the table names ("OFF by default", "only with `--prove`", "Never build it", "waves", "attempt 3 and later run on Opus", "Nothing in `--auto` waits for the user"). Add:

- check 4: every subcommand in the argument hint has a section, and every one except `help` has a help-table row (this replaces `test_help_routes_every_subcommand`);
- check 6: pack skills named in SKILL.md (`/pstack:<x>`, ``Pocock `<x>` ``, ``gstack `/<x>` ``) are a subset of the installed-check lists.

Leave `test_run_guard.py` and the installed-pack tests untouched. Check 4 fails today on `routes` (it has no help row); ticket 05 adds the row, so mark check 4 `xfail(strict=True)` with that reason and let 05 remove the mark.

- [ ] Every row of the spec's disposition table is applied; no assertion in the suite is a sentence longer than a token or path.
- [ ] Each owner decision a deleted assertion guarded still has a token or structure assertion: Prove gated by `--prove`, arena outside build, QA outside build, ship separate from deploy, checks before **Build**, maintain-verification-skill only before **Build** or in harden.
- [ ] Check 6 catches a mutation: add "run Pocock `made-up-skill`" to SKILL.md and it turns red. Restore from a scratchpad backup.
- [ ] `python3 -m pytest -q` is green (check 4 is xfail).
- 2026-12-03 (TDD worker, test-only): applied the disposition table in tests/test_skills.py. Deleted `test_missing_setup_asks_then_runs_it`; replaced `test_help_routes_every_subcommand` with check 4 (xfail strict until ticket 05 adds the `routes` help row; 05 removes the mark); added check 6 plus a scan fixture; swapped sentence assertions for tokens or `step()` order. The build-ordering merge was already done in 02. Check 6 forced the installed-check lists to grow: GSTACK +qa-only, build-check; POCOCK +diagnosing-bugs, improve-codebase-architecture; PSTACK_SKILLS +arena (all named in SKILL.md, all installed). Mutation `run Pocock `made-up-skill`` fails check 6 naming it; restored, green (91 passed, 1 xfailed).
- 2026-12-03: merged in PR #7 (squash 255b3ea on autopilot/t3-routing-followups) after a clean independent recheck at 57da10a.
