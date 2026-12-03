# 02: T3 dispatches the security check on the selected review route

**What to build:** under T3, build's Security step runs as a fresh delegate. It runs on the selected review route: heavy-review for a PR holding Heavy work, independent code review otherwise. The delegate's own checkout is at the candidate SHA, and it works from the base and candidate SHAs. A Codex target runs its own installed `gstack-cso` skill, and a Claude target runs `cso`. Both call the same launcher. The result comes back to the orchestrator, which records it with the other checkpoints and applies the merge gate or parks the PR exactly as ticket 01 defines.

See the spec's "Seam: harness (existing, candidate 1)" and decision D1.

Blocked by: 01

Status: resolved (merged to integration)

Weight: Standard, because it is prose plus one test. It changes which route audits Heavy PRs (D1, flagged).

## Acceptance criteria

- [ ] **The T3 guide's stage table:** `cso` inherits the selected review route, and its work column names build's Security step.
- [ ] **The route editor line** says security review inherits the selected review route.
- [ ] **The review-dispatch paragraph gains one sentence covering:**
  - a fresh delegate with isolation=worktree from the candidate SHA;
  - base and candidate SHAs in the brief;
  - verify HEAD and a clean tree before `start`;
  - Codex reads `~/.codex/skills/gstack-cso/SKILL.md`, Claude reads `cso`;
  - up to three nested challenge reviewers authorized on the same route;
  - return findings in the result and post them nowhere.
- [ ] **The T3 guide restates nothing from build's Security step:** no trigger, no clean definition, no park rule.
- [ ] **Test Codex `gstack-cso`:** when `~/.codex/skills` exists, the skill file exists and the launcher path it names is executable. The test skips otherwise. Shown red once via a scratchpad copy. `python3 -m pytest -q` is green.
- [ ] **Live proof in the PR:** dispatch the Security step through `delegate_task` to the Codex fallback target (`codex gpt-6.2-astra`) against ticket 01's fixture auth head. Paste:
  - the brief;
  - the delegate's `start` command;
  - its report's first line, which must be **complete** with a supported finding, or **not assessed** naming a sandbox prerequisite, which then goes on the decision list as an owner question about the Codex child's sandbox.

  Settle the thread, remove its worktree with `git worktree remove` (never `--force`), and delete the fixture with `cc-clean`.
- [ ] `/autopilot routes show cso` in T3 prints the selected review route and its source as "inherited (selected review route)".

## Comments

- 2026-12-03 orchestrator: live proof. Dispatched build's Security step via `delegate_task` to `codex gpt-6.2-astra` (reasoningEffort high, clientRequestId `cso-t3-02-live-proof-astra`) against a recreated fixture (base/merge-base `0f74d25`, auth head `f61bd31`). The brief named `~/.codex/skills/gstack-cso/SKILL.md`, a clean detached checkout verified at the candidate, static `--diff --base` only, findings returned not posted, up to three nested challenge reviewers.
  - start: `/Users/jensencarlsen/.codex/skills/gstack/bin/gstack-cso-launcher start --repo <scratchpad>/cso-fixture-head --diff --base 0f74d25b88ac9178ecf6dd7adbe056b7f368cb0d`
  - run `1796327460319-e15dc34afc387bb7`, first line: `complete — default (diff against 0f74d25b88ac9178ecf6dd7adbe056b7f368cb0d)`
  - supported finding: `54e10b685a50807fde2caffddc23647e`, high, `app.py:12`; hypotheses 0. Worktree removed. `cc-clean` refuses a directory holding a repository, so the fixture is left for the 24h scratchpad sweep.
  - So the T3-launched Codex child can run `/cso` (no sandbox prerequisite surfaced; spec's "Not verified" item 1 is answered).
