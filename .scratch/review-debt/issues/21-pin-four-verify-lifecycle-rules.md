# 21: Pin the four verify-lifecycle rules PR #8 left untested

Status: needs-triage
Blocked by: None (can start immediately)
Weight: Lite. Tests only.

**What to build:** add one test per rule in skills/autopilot/SKILL.md, each proven by deleting its rule and watching the test fail:
- setup's **Verify skill** step runs verify "only with `--prove`";
- a direct `/autopilot verify` call refreshes "regardless of age";
- build uses the integration branch and the verify commit lands "before any ticket lands";
- the verify commit goes in the same `chore: autopilot setup` commit.

- [ ] Four tests, each failing when its rule is deleted.
- [ ] `python3 -m pytest -q` green.

## Comments

- 2026-12-03: filed from the PR #8 arbiter ruling on recheck 2 (https://github.com/launchstack-dev/pocock-orchestration/pull/8#pullrequestreview-6173573874): the spec's Testing Decisions didn't require these tests, so they are new scope, not a defect.
