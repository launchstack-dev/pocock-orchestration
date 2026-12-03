# 18: Loosen the named-steps test helpers

Status: needs-triage
Blocked by: None (can start immediately)
Weight: Lite. Test-only.

**What to build:** the PR #7 arbiter deferred two test smells from the named-steps work. `test_step_references_use_names` hard-codes about 25 (section, step) pairs copied from SKILL.md, so it acts as a change detector rather than an independent check. Several regexes in `tests/test_skills.py` repeat the same citation shape. Replace the hard-coded list with the resolver plus the "no bare numbers" scan, which already cover the rule, and share one citation regex.

- [ ] No hard-coded list of citation pairs; the resolver and the number ban still fail on a dangling or numbered citation (mutation check).
- [ ] One citation regex, used everywhere.
- [ ] `python3 -m pytest -q` green.

## Comments

- 2026-12-03: filed by the orchestrator from the PR #7 arbiter ruling (deferred, not blocking).
