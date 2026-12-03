# Spec: run-guard is the one definition of a hard stop

Status: resolved via PR #13
Candidate 3 of the architecture review (slug `hard-stops`). Planned with `/autopilot plan --auto-grill` at HEAD e38126d; Pocock and gstack only, no pstack.

## Problem Statement

The owner launches unattended `/autopilot run`s in bypass mode and relies on "hard stops" to keep an agent from deploying, touching secrets or moving real money. Right now six places define a hard stop, and they don't agree:

- build's **Hard stops** list: migrations, customer email, production config, secrets, anything irreversible;
- the run intro says "the hard stops are mechanical", then lists what `bin/run-guard.sh` blocks: deploys, remote migrations, secrets, live Stripe, force push, push to main, admin merge;
- the guard itself has no pattern for customer email or production config, so the claim that they are mechanical is false;
- README repeats build's list; setup's always-on deny rules cover two guard patterns; T3.md requires enforcement "for every selected harness" while the owner's routes run builders on Codex, which has no adapter.

The guard is turned on and off by two prose obligations: `touch …/autopilot-run` on the first turn, and "remove that file whenever the run stops, for any reason". A run that crashes leaves deploys blocked in that repo, with no record of which run set the marker or when. A second run in the same repo shares the marker, so the first run to stop removes the guard from the other. If `jq` is missing, the guard sees an empty command and allows everything, even with a run active.

## Solution

`bin/run-guard.sh` becomes the single definition of the **guarded stops**. It declares each category once, under a name and a one-line comment, and prints them. All prose points to it, plus one short list of **judgment stops**: the things no command pattern can catch, held at the merge gate. The guard also owns its own lifecycle (`on`, `off`, `status`), so turning it on, turning it off, detecting a stale marker and checking registration are commands with exit codes rather than prose the lead has to remember. A Codex adapter, pending the owner's approval, makes the seam real, so that unattended T3 runs on the owner's routes become possible.

## User Stories

1. As the owner, I want one place that says which commands a run can never execute, so that I can audit the hard stops by reading one file.
2. As the owner, I want every doc that mentions hard stops to point to that place rather than restate it, so that the lists can't drift again.
3. As the owner, I want the docs to stop calling customer email and production config "mechanical", so that I know which stops rely on an agent's judgment.
4. As the owner, I want a blocked command to name its category, so that the decision-list entry says why it waited.
5. As a run lead, I want `run-guard.sh on <run>` to turn the guard on, so that turning it on is a single command with an exit code.
6. As a run lead, I want `run-guard.sh off <run>` at every stop, so that turning it off can't remove another run's guard.
7. As a run lead, I want `on` to refuse when another run's marker is present, so that I stop and report instead of sharing the guard with an unknown run.
8. As a run lead relaunched after a crash, I want `on` with the same run id to succeed, so that resuming my own run is not blocked by my own marker.
9. As the owner, I want a stale marker's block message to name the run, when it started and the exact `off` command, so that I can clear it in one step.
10. As the owner, I want a stale marker to keep blocking until someone clears it, so that a slow but live run never silently loses its guard.
11. As a run lead, I want `run-guard.sh status claude` to exit nonzero when the Claude hook is not registered, so that "if it isn't registered, stop" is a check rather than a grep I improvise.
12. As a T3 orchestrator, I want `run-guard.sh status <harness…>` for every harness the run's routes select, so that T3.md's "enforced for every selected harness" can be checked.
13. As the owner, I want setup's once-per-machine step to use the same `status` check, so that setup and run agree on what "registered" means.
14. As the owner, I want the guard to block, not allow, when a run is active and the payload can't be parsed (for example, `jq` is missing), so that a broken dependency fails closed.
15. As the owner, I want remote data writes (`wrangler d1 execute --remote` and the like) blocked during a run, so that "production data" in the charter's human tier has a mechanical half.
16. As the owner, I want local and read-only routine work (`--local` migrations, `stripe get`, feature-branch pushes, `--match-head-commit` merges) to keep passing, so that the guard doesn't stall runs.
17. As a maintainer, I want a test that fails when a declared category has no blocked example, so that a category can't exist without a pattern that fires.
18. As the owner, *(pending owner)* I want Codex shell calls routed through the same guard, so that builders on Codex can run unattended under T3.
19. As the owner, I want the always-on deny rules described as a subset of the guard's force-push and push-to-main categories, so that the deny rules don't read as a seventh list.
20. As a reader of README, I want one line that says hard stops wait for me and where they are defined, so that the README stays short and correct.

## Implementation Decisions

**Module: the run guard.** One bash script, about 50–60 lines (the current one is 30), with a pytest. In codebase-design terms it is a deep module: the interface is small and the implementation holds all the behaviour.

- **Interface:**
  - *Hook mode* (no arguments): reads the harness's PreToolUse JSON from stdin. It exits 2 with a stderr message naming the category, the run and the exact `off` command, or exits 0.
  - `on <run>`: turns the guard on for this repo's git common dir. It refuses (exit 1, printing the active run and when it started) if another run's marker is present. With the same run id it is idempotent.
  - `off <run>`: removes the marker only when it belongs to `<run>`.
  - `status [harness…]`: prints the active run (or none), each harness's adapter registration, and a `stops:` line naming every declared category. It exits nonzero if any named harness is unregistered.
- **Invariants:** active means a marker exists in the git common dir, so every worktree and subagent of that repo is covered and nothing else is. The no-marker path costs one `git` call. A marker that exists but can't be read, or a payload that can't be parsed while a run is active, blocks. A marker written by the old `touch` (empty) still blocks and can be removed with the command its message prints.
- **Run id:** the launcher's prompt slug (`./prompts/<slug>.md`), which every run has, charter or not.
- **Categories (declared in the script, one name and one comment each):** `deploy`, `remote-data` (the old remote-migration pattern widened to any `wrangler`/`void` command with `--remote`), `secrets`, `live-money`, `force-push`, `push-to-main`, `admin-merge`. Regexes carry over unchanged except `remote-data`.
- **Stale markers fail closed.** There is no TTL and no heartbeat: auto-expiry would silently unguard a slow live run in bypass mode. A stale marker shows up in two places: in every block message, and at the next run's `on`, which refuses and stops that run with the exact `off` command for the owner.
- **Judgment stops** (one list in SKILL.md, under build's **Hard stops**): a PR that adds a database migration, emails real customers, or changes production config or secrets handling never merges without the user, and any other irreversible action waits. The merge gate holds these. No pattern can, because they live in PR content or in intent, not in a command's text.
- **Seam: harness adapters.** The Claude PreToolUse hook (registered in `~/.claude/settings.json`) is the only adapter today, so the seam is hypothetical. A Codex PreToolUse hook would be the second adapter *(pending owner, ticket 03)*, which makes the seam real. Lifecycle commands are plain shell, so they work from any harness without an adapter.
- **Prose becomes pointers:**
  - build's **Hard stops** is the one prose block: guarded stops are "the categories `run-guard.sh status` lists", followed by the judgment list.
  - The run intro drops its restated list and says that `status claude` (and each selected harness under T3) must exit 0.
  - The run's First turn calls `on <slug>`. Its Stop rule and the turn-bound stop call `off <slug>`.
  - Setup's once-per-machine step checks with `status claude` and describes the deny rules as an always-on subset of two categories.
  - README:76 becomes one pointer line. T3.md:12 says to run `status <each selected harness>`.
- **Unchanged:** the charter's `human` tier is about decisions, not commands, and stays where it is (see the dependency on candidate 2). The always-on deny rules in `~/.claude/settings.json` stay, because editing global settings needs the owner's yes and nothing here requires it. gstack `careful`/`guard` stay separate: they are session-scoped, skill-loaded hooks that ask before destructive local operations. They don't cover deploys, secrets or live money, aren't scoped to a repo's run, and don't reach subagents in other worktrees. So no pack skill does this job, and the guard stays autopilot's own, as CLAUDE.md requires. The only overlap is force-push, which is harmless.
- `/autopilot build` does not turn the guard on. Build is attended, and guarding it would block the owner's own deploys in other sessions of the repo.

## Testing Decisions

- Tests exercise the guard only through its interface: stdin payloads, subcommands and exit codes, plus stderr where the category name is the contract. They never parse the script. Prior art is `tests/test_run_guard.py` (a module-scoped temp git repo, a parametrized block list and an allow list).
- **Category completeness:** a dict maps each category to one example command. The test reads the `stops:` line from `status` and asserts that the set equals the dict's keys. Each example must exit 2 with `[<category>]` in stderr. A category with no firing pattern, or an example whose category is undeclared, fails.
- **Regression contract:** every block and allow case in today's test still holds (the iron rule: the regexes are being restructured). New cases are `wrangler d1 execute DB --remote …` blocked and `… --local` allowed.
- **Lifecycle:** on → blocks; off → allows; `on` with the same id is idempotent; `on` with another id refuses, exits 1 and leaves the marker; `off` with another id leaves the marker; a legacy empty marker blocks and its printed `off` command removes it; `on` outside a git repo errors.
- **Fail closed:** with a run active, an unparseable payload exits 2. Simulate a missing `jq` with a PATH that lacks it.
- **Registration:** `status claude` with HOME pointed at a temp dir, with and without a settings.json that registers the hook (exit 0 or 1).
- **Codex adapter (ticket 03):** a recorded real Codex payload for a shell call, replayed through hook mode, blocks. A one-off live probe in a scratch CODEX_HOME confirms the block, and its output is attached as evidence; it is not a committed test, because it needs a model call.
- There are no new tests that assert prose phrases (see the dependency on candidate 6). The existing `test_skills.py` run-section assertions still hold.
- Deployed-environment boundaries: none. This is local tooling.

Coverage diagram:

```
hook stdin ─┬─ no git repo ─────────────────────────── exit 0   [test: off_outside_repo]
            ├─ no marker ───────────────────────────── exit 0   [test: off_when_inactive]
            └─ marker ─┬─ payload unparseable/jq gone ─ exit 2   [NEW fail-closed]
                       ├─ matches category C ────────── exit 2 + [C] + run + off-cmd  [NEW per-category]
                       └─ no match ──────────────────── exit 0   [allow list]
on <r>  ─┬─ none ─→ write r+time          [NEW]
         ├─ r ────→ ok (resume)           [NEW]
         └─ other → exit 1, untouched     [NEW]
off <r> ─┬─ r / legacy ─→ remove          [NEW]
         └─ other ──────→ untouched       [NEW]
status h… → run, adapters, stops: …; exit≠0 if any h missing   [NEW]
```

## Out of Scope

- New patterns for customer email or production config. No command shape identifies them without false positives, so they stay judgment stops.
- A mechanical diff check in the merge gate, such as blocking merges whose diff adds a migrations directory. It's a possible follow-up, but not part of this change.
- Changing or removing the always-on deny rules in `~/.claude/settings.json`.
- Guarding `/autopilot build` or attended sessions.
- More than one concurrent `/autopilot run` per repo: `on` refuses the second.
- The charter's Autonomy tiers and the decision list's format (candidate 2).

## Further Notes

### Decision list

1. **Build a Codex adapter for the guard (ticket 03)?** *(pending owner: new seam)* ➡️ Yes. `~/.config/autopilot/routes.md` routes the builder, fixer and triage roles to Codex, and T3.md requires every selected harness to be enforced before an unattended run, so today no unattended T3 run on the owner's routes is supported. The adapter includes a once-per-machine registration in global Codex config, which setup asks the owner about in the same single ask as the Claude hook.

Agent-approved, recorded so the owner can overturn any of them:

- stale markers fail closed (no TTL);
- run id = prompt slug;
- `on` refuses a second run;
- `remote-data` widened to any `--remote` wrangler/void command;
- deny rules kept;
- the charter `human` tier left alone;
- build not guarded;
- no `list` subcommand (`status` prints the categories).

### Engineering review (gstack `/plan-eng-review`, applied inline)

- **Scope:** 5 files changed (the script, its test, SKILL.md, README.md, T3.md) and no new modules, under the complexity threshold. What already solves part of this: gstack `careful` covers destructive local operations, but it is session-scoped and doesn't cover these categories (see above). The minimum is tickets 01 and 02; 03 is deferrable and gated on the owner.
- **Architecture:** one module and one seam. Single point of failure: the hook not being registered, which `status` now catches. Realistic failure: the Claude session crashes mid-run and the marker stays. That is handled by failing closed, a block message that names the run, and the next `on` refusing.
  - Second failure: a T3 Codex builder runs `wrangler deploy`, which is unguarded today. It is handled by `status codex` exiting nonzero, which keeps T3 runs attended until ticket 03 lands.
- **Code quality:** the old silent fail-open on a missing `jq` is fixed. The legacy empty marker stays compatible. The categories stay declarative data, not branches.
- **Tests:** see the diagram. The regression rule is met by carrying the old block and allow lists forward.
- **Performance:** the hook runs on every Bash call machine-wide. Keep the no-marker path to one `git rev-parse` before any `jq`. Today's script calls `jq` first to read `cwd`, so the implementer may keep that as long as it stays a single call. `status` is off the hot path.

### Glossary and ADR proposals

- **Hard stop**: an action that waits for the user, whatever autonomy the charter grants. It is either a guarded stop or a judgment stop.
- **Guarded stop**: a hard stop the run guard blocks mechanically. The categories are declared only in the guard.
- **Judgment stop**: a hard stop no pattern can catch (PR content or intent), held at the merge gate.
- **Run guard**: the module that declares the guarded stops and enforces them while a run is active in a repo. It owns its own on/off/status.
- **Guard adapter**: a harness's PreToolUse registration that feeds its shell calls to the run guard.
- **ADR-0002 (draft):** "Hard stops are defined by the run guard, and a stale run marker fails closed." The context is the six disagreeing lists and the bypass-mode risk. The decision is a single declaration in the guard, judgment stops listed once, no TTL, one run per repo. The consequence is that a crashed run leaves deploys blocked until the owner runs the printed `off` command.

### Dependencies on other candidates

- **Depends on candidate 1 (`role-policy`):** which harnesses a run selects, and so which `status <harness…>` to check, comes from the role policy. This spec only provides the check.
- **Depends on candidate 2 (`ask-module`):** the block message and the closing list say "put it on the decision list with the exact command and a recommended answer". If candidate 2 renames or reshapes the decision list, the message follows. The charter `human` tier belongs to candidate 2.
- **Depends on candidate 6 (`named-steps`):** the prose pointers cite "build's Hard stops", "the run's First turn" and "Stop" by name. Any prose-consistency test follows candidate 6's style.
- **Touches candidate 4 (`acceptance-runner`):** both edit the run's Stop rule (this spec adds `off <slug>` there). Whichever lands second rebases the line.

### Not verified

- **Codex adapter specifics** (from installed files, codex-cli 0.172.0):
  - *Confirmed:*
    - Codex has a stable `hooks` feature with PreToolUse events, configured through `hooks.json` (a plugin's `hooks/hooks.json` and a per-config-layer file) using Claude's schema shape (`matcher`, `hooks[].type = "command"`);
    - Codex supports `hookSpecificOutput.permissionDecision = "deny"`, and the binary contains "Command blocked by PreToolUse hook";
    - Codex also has prefix-only execpolicy rules (`~/.codex/rules/*.rules`, `prefix_rule(pattern, decision)`), which can't express these regexes or run scoping.
  - *Unverified:*
    - the tool name Codex sends for shell calls (the matcher);
    - whether `tool_input.command` is a string or an argv array;
    - whether exit code 2 blocks the way it does in Claude Code, or only the JSON decision does;
    - where a user-level `hooks.json` lives (`~/.codex/hooks.json` doesn't exist today);
    - whether T3-launched Codex children load user hooks.

  Ticket 03 starts by proving these.
- Whether the owner ever runs two `/autopilot run`s in one repo at once. If so, `on`'s refusal needs to become a multi-run marker.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Build record

| Ticket | Role | Route | Base | Dispatch | Candidate | Result |
|---|---|---|---|---|---|---|
| 01 b1 | TDD worker | claude sonnet | 1b01617 | native Agent | c609e4a | 10 red as intended |
| 01 b1 | builder | codex gpt-6.2-sol medium | c609e4a | hard-stops-01-b1-build-r1 (T3) | b6e4e66 | green, 197; guard 51 lines |
| 01 b2 | TDD worker | claude sonnet | b6e4e66 | native Agent | ed6e616 | 4 red as intended |
| 01 b2 | builder | codex gpt-6.2-sol medium | ed6e616 | hard-stops-01-b2-build-r1 (T3) | 43b1aae | merged, 203; SKILL.md 363→358 |
| 02 | TDD worker | claude sonnet | 2833240 | native Agent | 432841c | red as intended |
| 02 | builder | codex gpt-6.2-sol medium | 432841c | hard-stops-02-build-r1 (T3) | d1f2422 | green; speculative perl lock removed in 3c493a8 |
| 02 | orchestrator | session | d1f2422 | direct | 3c493a8 | merged beab6d5 |
| 03 | probe | codex | beab6d5 | direct | df7d273 | Codex PreToolUse payload matches Claude's |
| 03 | TDD worker | claude sonnet | df7d273 | native Agent | 1353424 | red as intended |
| 03 | builder | codex gpt-6.2-sol medium | 1353424 | hard-stops-03-build-r1 (T3) | 845d5a2 | 219, tests/ untouched; guard 102 lines (reason in ticket) |
| base merge | orchestrator | session | beab6d5 + t3 df38b3b | direct | 8ca44ab | ask-module conflicts resolved, 240 |
| 03 merge | orchestrator | session | 8ca44ab | direct | 9e8a6a9 | setup ask kept Ask's form, 245 |
| review fix r1 | orchestrator | session | e6ae832 | direct, test-first | 492c102 | code-review findings: off exit, Bash-only, git -C, codex when installed; base merge with cso-t3; 258 |
| review | independent code review | claude claude-sonnet-5-5 | e6ae832 | pr13-review-492c102 (T3) | 492c102 | NOT CLEAN, 4 findings |
| review fix r2 | orchestrator | session | 492c102 | direct, test-first | ecac198 | push terminators, refs/heads, -fu; Codex trust caveat; no self-disarm; 270 |
| recheck r2 | independent code review | claude claude-sonnet-5-5 | 492c102 | pr13-recheck-r2-ecac198 (T3) | ecac198 | CLEAN; PR #13 merged as 1ef1ccd |
