# 03: One review granularity in both adapters

**What to build:** a build in plain Claude Code reviews the same way a T3 build does.
The recommended rule follows ADR-0001:

1. Each ticket candidate gets a fresh independent review against its base before
   `implement-spec`'s merger merges it to integration.
2. The PR keeps one independent review, which covers integration edits.
3. The merge gate follows.
4. Heavy tickets take the heavy-review route.

The rule is stated once in `## Roles`. Build steps 6 and 9 point to it.

Blocked by: 01, and owner decision **D1**. If the owner picks the alternative (one
review per PR everywhere, per ticket for Heavy only), this ticket instead amends
ADR-0001 ¶4 and the T3 guide's per-ticket review lines, and leaves the Claude build
as it is.

Status: resolved (PR #9, 8c4ef72)

Weight: Standard. It changes what the merge gate consumes and adds a review session per ticket on the Claude path, a token-cost change.

## Acceptance criteria

- [ ] **`## Roles` states the review duties once,** and they match ADR-0001 as decided.
- [ ] **Build step 6** (implement-spec) says where the per-ticket review sits: after the implementer, before the merger, on the independent code review route. A non-clean review goes to a fixer, under the attempt rule.
- [ ] **Build step 9 and the merge gate** say what they consume: every ticket review is clean and the PR review is clean.
- [ ] **The T3 guide's review lines** reference `## Roles` and restate nothing.
- [ ] **A consistency test** in `tests/test_skills.py` fails if build step 9 and the T3 guide disagree on which reviews the merge gate needs. It is shown red first, and `python3 -m pytest -q` is green.

## Comments

- 2026-12-03: owner accepted every recommended decision (A–P in the planning thread); this ticket waits only on its `Blocked by:` tickets now.
- 2026-12-03: Applied D1 to the Claude build and T3 adapter. The baseline reproduced all three expected failures. All 144 tests passed after the prose edits.
