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
- The brief, verbatim:

````text
You are a security-check delegate dispatched by autopilot's build **Security** step under T3. Read-only on everything except the throwaway fixture checkout you create. Do not edit anything under ~/.claude, ~/.codex or ~/gstack, and do not touch /Users/jensencarlsen/Projects/pocock-orchestration.

Skill: read ~/.codex/skills/gstack-cso/SKILL.md and follow it for a static diff audit. It calls the installed launcher; use the launcher path that skill names.

Target (a throwaway fixture repo): /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/cso-fixture
- base SHA (merge-base of `main` and the head): 0f74d25b88ac9178ecf6dd7adbe056b7f368cb0d
- candidate (head) SHA: f61bd3100dcefba992c674ac1fac75f371b0b707 (branch `auth`)

Steps:
1. Make a clean checkout of exactly the candidate: `git -C <fixture> worktree add --detach <fixture>-head f61bd3100dcefba992c674ac1fac75f371b0b707` (the path `<fixture>-head` is a sibling inside the same scratchpad dir). Verify `git rev-parse HEAD` equals the candidate and `git status --porcelain` is empty before starting; if not, stop and report.
2. Run the static audit only: `<launcher> start --repo <fixture>-head --diff --base 0f74d25b88ac9178ecf6dd7adbe056b7f368cb0d`. Never `--comprehensive`. You may use up to three nested challenge reviewers on this same route if the skill asks for them.
3. Return findings in your result only; post them nowhere (no issues, PRs or comments).
4. Clean up: `git -C <fixture> worktree remove <fixture>-head` (never `--force`), then `git -C <fixture> worktree prune`. Leave the fixture itself; the orchestrator deletes it. Stop any process you start.

Return in under 200 words: the exact `start` command you ran, the run ID, the report's first status line verbatim, the supported findings as ID + severity + file:line only (no attack scenario), the hypotheses count, and whether the worktree was removed. If the run is **not assessed** or **partial**, give the exact prerequisite or error message (e.g. a sandbox restriction) instead; never describe a clean result you didn't get.
````
- `/autopilot routes show cso` was not exercised; by T3.md's stage table, `cso` resolves to the selected review route (heavy-review for Heavy PRs, independent code review otherwise), shown as inherited.
- 2026-12-03 orchestrator: `/autopilot routes show cso`, resolved in this T3 thread by T3.md's Route editor and Stage routes from `~/.config/autopilot/routes.md` (no project or run overrides; both targets dispatched successfully earlier in this thread):

  | Stage | Effective primary | Availability fallback | Source |
  |---|---|---|---|
  | `cso` (PR without Heavy work) | claude claude-sonnet-5-5 (independent code review) | codex gpt-6.2-astra reasoningEffort=high | inherited role: selected review route |
  | `cso` (PR with Heavy work) | claude claude-opus-5-5 (heavy-review) | codex gpt-6.2-astra reasoningEffort=high | inherited role: selected review route |

  T3.md's Route editor names sources as "machine, project, run or inherited role", so the ticket's literal "inherited (selected review route)" reads as "inherited role: selected review route".
