# 22: Build's Report points to Roles for per-attempt routes

Status: needs-triage
Blocked by: None (can start immediately)
Weight: Lite. One line and one test.

**What to build:** build's **Report** list should point to `## Roles` for the per-attempt routes and the flags that changed a route, without restating them. Add a test on the Report list.

- [ ] Build's **Report** cites `## Roles` for route-per-attempt and changed-flag items.
- [ ] A test on the Report list; `python3 -m pytest -q` green.

## Comments

- 2026-12-03: deferred by the PR #9 arbiter (recheck 3, https://github.com/launchstack-dev/pocock-orchestration/pull/9#pullrequestreview-6174397568): `## Roles` already states both, once.
