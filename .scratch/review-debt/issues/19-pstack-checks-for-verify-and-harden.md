# 19: Every pstack-only path says it needs pstack

Status: needs-triage
Blocked by: None (can start immediately)
Weight: Lite. Prose plus a consistency test.

**What to build:** after PR #7, only build's **Verify-skill check** tests for pstack (`skill blast-radius`). Setup's **Verify skill** step, `/autopilot verify` and `harden` (all pstack steps) rely on the general skip rule without saying they can't work without pstack, and README's `--prove`, `verify` and `harden` rows don't say they need it. Make each pstack-only path say so once, by pointing at the skip rule's exception sentence rather than restating it.

- [ ] Setup's **Verify skill**, `/autopilot verify` and `harden` each cite the skip rule's `--prove`/`verify` exception (or harden's equivalent) instead of failing silently.
- [ ] README's `--prove`, `verify` and `harden` mentions say they need pstack.
- [ ] A consistency test: every section whose steps are all `/pstack:` steps cites the exception.
- [ ] `python3 -m pytest -q` green.

## Comments

- 2026-12-03: filed by the orchestrator from the PR #7 clean recheck (non-blocking note, https://github.com/launchstack-dev/pocock-orchestration/pull/7#pullrequestreview-6172779627).
