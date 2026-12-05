# Spec — One acceptance runner: `bin/acceptance` decides when a run is done

**Status:** resolved via PR #14

Source: architecture review of the autopilot skill stack, candidate 4
(`acceptance-runner`), planned 2026-12-03 at HEAD e38126d with `/autopilot plan
--auto-grill` (Pocock and gstack only; pstack skipped by the owner's instruction).
Intent of the feature it deepens: commit e38126d ("done means the acceptance
checks pass, not the tickets running out").

## Problem Statement

The owner launches an unattended `/autopilot run` and walks away. The run is
supposed to stop when the product works: every acceptance check in
`docs/agents/acceptance.json` exits 0 on the base branch HEAD. Today that
definition of done is prose, and it is re-explained in seven places:

| Where (HEAD e38126d) | What it says |
|---|---|
| `skills/autopilot/SKILL.md:131` charter step 1 | the list's format; "status is always the result of running the checks" |
| `SKILL.md:133` dry run | "run every acceptance check once on the base branch and show the output" |
| `SKILL.md:293` run, first turn | "run every acceptance check on the base branch HEAD to get the baseline" |
| `SKILL.md:302` each turn, step 1 | "run every acceptance check again on the base branch HEAD" |
| `SKILL.md:315-316` report and stop rule | "the acceptance table (each check, its exit code)"; stop when every non-owner check exits 0 |
| `SKILL.md:326` `/goal` launcher | "the output of running every check … with every check other than owner exiting 0" |
| `skills/autopilot/T3.md:72-76` Unattended run | run them "in a clean checkout of the base branch HEAD and never in a builder's worktree" |
| `~/.claude/skills/fable-prompt-engine/SKILL.md:28, :82, :86` | the list is the engine's `tests.json`; the dry run "runs every check once"; the condition asks for "surfaced check output" |

Consequences the owner would feel:

- **Only T3.md says where to run the checks.** A Claude-native lead following
  SKILL.md alone runs them in whatever checkout it is in: its own, with
  uncommitted files and stale `node_modules`, or a builder's worktree. A check
  can go green on files that are not on the base branch, and the run stops
  "done" on a product that is not.
- **Nobody says what happens to a check that hangs.** A test runner that drops
  into watch mode, or an e2e suite waiting on a port, stalls the lead's turn.
- **Nobody says how a fresh checkout gets its dependencies.** In a clean
  checkout every `bun test` check fails for the wrong reason.
- **The `/goal` evaluator (Haiku, no tools) judges whatever table the lead
  chose to print.** Seven paraphrases produce seven table shapes. The thing
  that decides whether the run is over has no fixed format to read.

## Solution

One small module, `skills/autopilot/bin/acceptance`, owns "run the acceptance
list". Its whole interface is one command:

```text
~/.claude/skills/autopilot/bin/acceptance <ref>
```

It makes a clean, detached checkout of `<ref>` under the repo's
`.claude/worktrees/`, runs the list's optional `setup` command, then each check
with a timeout, prints a fixed-format table ending in one verdict line, removes
the checkout with `git worktree remove` (never `--force`), and exits 0 only when
every non-owner check passed. Every caller says "run `bin/acceptance` and paste
its output"; the `/goal` condition asks for that output. The prose that
re-explains the mechanics is deleted, not reworded. There is no tracker logic in
it: it reads one JSON file at one commit and runs commands.

## User Stories

1. As the owner, I want the run to decide "done" by one command whose output I can read, so that I know exactly what "done" meant when I come back.
2. As the owner, I want acceptance checks to run on a clean checkout of the base branch, so that uncommitted or unmerged files never make a check pass.
3. As the owner, I want the checkout made and removed by the runner itself, so that no stale worktree is left on a disk-constrained machine.
4. As the owner, I want a check that hangs to be stopped after a bounded time and reported as `TIMEOUT`, so that one stuck test can't stall an overnight run.
5. As the owner, I want every process a check started stopped when the check ends, so that a background dev server never outlives it ("what you start, you stop").
6. As the owner, I want the fresh checkout's dependencies installed by one `setup` command written in the list, so that checks fail only for real reasons.
7. As the owner, I want a failed `setup` reported as "checks not run", distinct from "a check is red", so that an install problem never looks like a product problem.
8. As the owner, I want the `owner` checks listed separately with their measure text, so that the closing list tells me what only I can confirm.
9. As the `/goal` evaluator, I want a fixed table that ends with a single `verdict:` line, so that I can judge completion from the conversation without running tools.
10. As the run lead, I want one exit code that means "done" (0), one that means "not yet" (1) and one that means "couldn't run" (2), so that the stop rule is mechanical.
11. As the run lead, I want the last lines of each red check's output, so that I can brief `diagnosing-bugs` without rerunning the check.
12. As the run lead, I want a missing or malformed `acceptance.json` reported with exit 2 and a reason, so that I take the "charter without acceptance.json" path instead of guessing.
13. As the run lead, I want the runner to read the list from the same commit it tests, so that the checks and the code always agree.
14. As the run lead under T3, I want the same runner as a Claude-native lead, so that the T3 section only adds where I record the result.
15. As the charter author, I want the dry run to be the same command on the charter branch, so that what I 👍 at launch is exactly what the run will execute.
16. As the charter author, I want an optional per-check `timeout`, so that a legitimately slow e2e check doesn't read as red forever.
17. As the fresh closing reviewer, I want the runner's output for the base HEAD, so that I judge each green check against its measure, not against a paraphrase.
18. As a maintainer of this repo, I want the runner covered by a pytest against a temporary git repo, so that a change to it is proven the way `run-guard.sh` is.
19. As a maintainer, I want the runner in the same `bin/` as `run-guard.sh` and about its size, so that this repo doesn't regrow the engine commit 4b43dfc deleted.
20. As the owner, I want a list edit to show up in the runner's header, so that a merged PR that changed what "done" means is visible in the final output.

## Implementation Decisions

### The module (codebase-design)

- **Module:** `bin/acceptance`. **Interface:** one positional `<ref>`; the
  `docs/agents/acceptance.json` format at that ref; stdout format; exit codes
  0/1/2; side effects limited to one temporary worktree under
  `<main checkout>/.claude/worktrees/` and the processes its commands start.
  **Implementation:** ref resolution, worktree lifecycle, list validation,
  setup, per-check process-group execution with timeout, output tail capture,
  table rendering, cleanup.
- **Depth:** the interface is one argument and one verdict line; behind it sit
  the clean-checkout rule, dependency install, timeouts, orphan-process
  cleanup, worktree removal under the owner's no-`--force` rule, owner-row
  separation and the done computation. Seven call sites today each carry a
  partial copy of that behaviour.
- **Deletion test:** delete the module and the behaviour reappears in the
  charter's dry run, the run's first turn, each turn, the report, the stop
  rule, the launcher, T3.md and fable-prompt-engine, as it does today. It earns
  its keep.
- **Seam:** the command line is the seam between the run (lead, orchestrator,
  charter author, closing reviewer, `/goal` evaluator) and the checks. **One
  adapter**, so no internal seam is introduced for swapping "how checks run";
  the pytest drives it through the same command line callers use
  (the interface is the test surface).
- **Leverage:** every caller learns one command and one verdict line.
  **Locality:** where the checkout goes, how long a check may run, and what
  "done" means are fixed in one file; a change to any of them is one edit plus
  one test.

### Decisions settled in grilling (agent-accepted)

Each was drafted with a recommended answer and accepted because it creates no
new seam beyond D1, deletes no owner-facing command or flag, and contradicts
neither ADR-0001 nor the CLAUDE.md "only when no pack skill does the job" rule.

- **A1 Language: python3 standard library, not bash + jq.** macOS has no
  `timeout(1)` (it is Homebrew coreutils here, not guaranteed), and a check's
  children must be killed as a process group; `subprocess` with
  `start_new_session` and `os.killpg` does both, and `json` validates the list.
  Target ≤ 70 lines, executable, `#!/usr/bin/env python3`, no extension (like
  the deleted `frontier`).
- **A2 Interface: `acceptance <ref>`, ref required, no fetch.** The script
  resolves `<ref>^{commit}` and prints the SHA. It never touches the network,
  so the pytest needs no remote. The one caller instruction (below) is `git
  fetch origin <base>` then `acceptance origin/<base>`, because the merge gate
  merges on GitHub and a local `main` is stale until fetched.
- **A3 The list is read from `<ref>`, not the working tree.** Checks and list
  come from the same commit. The charter dry run therefore commits the draft
  on the charter branch first and runs `acceptance <charter-branch>`; that
  branch is base plus docs, so it tests base code with the new list.
- **A4 Checkout:** `git worktree add --detach` into a fresh
  `mkdtemp(prefix="acceptance-")` directory under
  `<main checkout>/.claude/worktrees/` (the owner's machine rule for worktree
  location; the main checkout is the parent of `git rev-parse
  --git-common-dir`, so the runner works when called from any worktree).
  Removal is `git worktree remove <path>` without `--force` in a `finally`.
  Ignored files (`node_modules`) do not block it (probed on git 2.54). If git
  refuses (a check wrote untracked, non-ignored files), the checkout is kept
  and stderr names the path, the refusal, and the fix: gitignore those files,
  then `cc-clean <path>` and `git worktree prune`. The exit code is unchanged.
  The runner never deletes files itself.
- **A5 Dependencies: an optional top-level `setup` command in the list.** The
  list becomes an object, `{"setup": "<command>", "checks": [ … ]}`, instead
  of a bare array. No lockfile detection: a repo with special needs would need
  this field anyway, and explicit beats clever. The array form shipped today
  (e38126d) and no repo under `~/Projects` has an `acceptance.json`, so no
  compatibility shim. A failing setup exits 2 with "checks not run".
- **A6 Timeouts and processes.** Default 600 s for `setup` and for each check;
  an optional per-check `"timeout": <seconds>`. Each command runs with
  `bash -c` in the checkout, its own session (process group), stdin from
  `/dev/null`, `CI=true` added to the environment unless set (no watch mode,
  no prompts), stdout+stderr to an anonymous temp file (a pipe would hang on a
  backgrounded child). On timeout: SIGTERM to the group, SIGKILL after 5 s,
  reported as exit 124 `TIMEOUT`. After every command, timed out or not, the
  group gets SIGTERM so a backgrounded server never outlives its check.
- **A7 Output format (the contract the `/goal` evaluator reads).** Red-check
  tails first, then the table, then the owner rows, and the verdict as the
  last line:

  ```text
  acceptance 3f2a9c1e7b04 (origin/main)
  list: docs/agents/acceptance.json @ 1c0ffee "charter: acceptance list"
  --- host-closes (exit 1, last 20 lines)
  …
  id            exit  result   seconds
  guest-votes      0  pass          12
  host-closes      1  FAIL           3
  offline-sync   124  TIMEOUT      600
  owner (the user confirms):
  real-printer  Receipts print on the shop's Epson
  verdict: NOT DONE (2 of 3 red: host-closes offline-sync)
  ```

  Verdict lines are exactly `verdict: DONE (n of n pass, k owner)`,
  `verdict: NOT DONE (r of n red: <ids>)` or `verdict: ERROR <reason>`.
- **A8 Exit codes:** 0 every non-owner check exited 0; 1 at least one red or
  timed out; 2 the checks could not run (bad ref, no list at that ref, invalid
  list, setup failed, worktree add failed). Done is exit 0 and nothing else.
- **A9 Validation (exit 2):** the list must parse; `checks` must be a non-empty
  list of objects with string `id`, `measure` and `check`; ids unique;
  `timeout`, if present, a positive number; at least one check that is not
  `owner` (a list of only owner checks has no mechanical done, which is what
  e38126d removed).
- **A10 Sequential checks.** Parallel checks would fight over ports and the
  machine's disk; ten checks is minutes, not hours.
- **A11 Header names the list's last commit** (`git log -1 -- <list>` at the
  ref), so a list edited mid-run is visible in the final output. See D2 for
  the rule that stops it happening unattended.
- **A12 One definition in prose.** SKILL.md's `/autopilot run` section gets a
  short **Acceptance checks** paragraph: the fetch-then-run command, "paste the
  whole output", "done is exit 0", "a unit's own report of a green check is
  evidence for the merge gate only; the run's table is this command's output
  after the merge", and "each unit's brief names the acceptance ids it should
  turn green" (both moved from T3.md, since they hold under either harness).
  Every other place names `bin/acceptance` or that paragraph and stops
  explaining. Charter step 1 keeps the list's format (it is the format's
  owner) and its literal `"check": "owner"`.
- **A13 The closing reviewer** (stop rule's fresh `opus` subagent; T3's
  closing check) receives the runner's output for the base HEAD with the
  charter and the list. Judging whether a check tests its measure as worded
  stays prose and judgment; the runner doesn't attempt it.

### Decision list (pending owner; planning continued on the recommendation)

- **D1 — Add `bin/acceptance` as a new module (a new seam between the run and
  its checks)?** ➡️ Yes. The run's definition of done is re-explained in seven
  places and only one says where to run it; one script gives one answer and a
  fixed output the Haiku evaluator can judge. No pack skill runs a list of
  acceptance commands, so this stays within the CLAUDE.md rule; it belongs to
  `/autopilot run`, already autopilot's own. `(pending owner)`
- **D2 — A unit's PR that changes `docs/agents/acceptance.json` parks for the
  user instead of merging?** ➡️ Yes. The runner executes the list's `setup`
  and checks as child processes, which `run-guard.sh` never sees (it inspects
  only the Bash tool's command, `bin/acceptance origin/main`). The list is
  attended by design (`SKILL.md:293`: "a run that thinks a check is wrong
  reports it rather than editing it"), but nothing enforces that against a
  builder's PR; one merge could redefine done or run a hard-stop command
  unguarded. One line in the run section; if candidate 3 lands first, the line
  goes in its single hard-stop list instead. `(pending owner)`
- **D3 — Edit the global `~/.claude/skills/fable-prompt-engine/SKILL.md`
  (lines 82 and 86) from this project?** ➡️ Yes, with a backup to the session
  scratchpad first. The owner's rule forbids editing global `~/.claude/`
  config from a project session without an explicit yes, and that file is not
  under version control (`git rev-parse` finds no repo), so the backup is the
  only undo. `(pending owner)`

## Testing Decisions

- **What a good test is here:** drive the runner through its command line
  against a real temporary git repo and assert on exit code, the verdict line,
  table rows and the worktree registry. No mocks of git or subprocess; the
  interface is the test surface. Prior art: `tests/test_run_guard.py` (module
  fixture `git init`, subprocess call, assert on return code).
- **New `tests/test_acceptance.py`** (one module fixture repo, committed lists
  per test via helper; checks are shell builtins so the suite stays under a
  few seconds):
  1. pass + fail + owner → exit 1; `pass` and `FAIL` rows; owner row with its
     measure; last line starts `verdict: NOT DONE` and names the failing id.
  2. all non-owner pass → exit 0; last line starts `verdict: DONE`.
  3. clean checkout: an uncommitted file and an uncommitted edit in the main
     checkout are invisible to a check (`test ! -e dirty.txt`); a check run
     against an older ref sees that ref's list and files.
  4. worktree lifecycle: after a run, `git worktree list` shows only the main
     checkout; a check that writes an untracked file leaves the checkout kept,
     stderr names its path, exit code reflects the checks only.
  5. setup: a `setup` that creates a file a check needs → pass; a failing
     setup → exit 2, `verdict: ERROR`, no check rows.
  6. timeout: `sleep 30` with `"timeout": 1` → `TIMEOUT`, exit 124 in the
     row, overall exit 1, returns in under 10 s.
  7. stragglers: `sleep 30 & echo up` → the runner returns in under 10 s (no
     pipe hang, group killed).
  8. errors → exit 2 with a reason: unknown ref; no list at the ref; invalid
     JSON; duplicate id; only owner checks.
- **`tests/test_skills.py`:** update `test_run_is_done_when_the_acceptance_checks_pass`.
  Its assertion `"docs/agents/acceptance.json on the base branch HEAD" in run`
  (line 208) is replaced by: `bin/acceptance` appears in the charter section,
  the run section and the launcher, and in T3.md's Unattended run; the
  charter still contains `acceptance.json` and `"check": "owner"`. Add one
  consistency assertion: the phrase "every acceptance check" (the old
  re-explanation) no longer appears in SKILL.md or T3.md. Depends on
  candidate 6 for the house style of such tests.
- **Regression contract (plan-eng-review IRON RULE):** behaviour preserved —
  done means every non-owner check exits 0 on the base HEAD; owner checks go
  on the closing list; the list is attended; the run doesn't stop because
  tickets ran out; `run-guard.sh` and its tests are untouched. Intentional
  changes — list shape (object with optional `setup`), checks run in a
  runner-made checkout under Claude too (not only T3), a timeout now exists,
  dry run commits before running.

## Engineering review (gstack `/plan-eng-review`, applied by the planner)

**Scope challenge.** What already exists: `git worktree`, Python's
`subprocess`/`json`/`tempfile`, the `run-guard.sh` + pytest pattern, the
owner's `.claude/worktrees/` convention and `cc-clean`. Minimum change: one
new script, one new test file, edits to SKILL.md, T3.md, test_skills.py and
the fable-prompt-engine skill. Complexity: 6 files, 1 new module, under the
8-file / 2-module gate. Nothing deferrable blocks the goal; lockfile
detection, parallel checks, a JSON output mode and a `--list` override were
considered and cut (see Out of Scope).

**1. Architecture.**

```text
 charter dry run ─┐
 run first turn ──┤   git fetch origin <base>
 each turn (merge)┤──────────────────────────► bin/acceptance origin/<base>
 T3 orchestrator ─┘                               │
                                                  ├─ rev-parse ref → SHA
                                                  ├─ worktree add --detach  .claude/worktrees/acceptance-XXXX
                                                  ├─ read list @SHA, validate ──(invalid/missing)──► exit 2
                                                  ├─ setup (pgroup, timeout) ──(fails)──────────────► exit 2
                                                  ├─ for each non-owner check: run, kill group, tail
                                                  ├─ print tails, table, owner rows, verdict
                                                  └─ finally: worktree remove (no --force) / keep + warn
                                                         │
                          exit 0 ──► stop rule holds; closing reviewer gets the output
                          exit 1 ──► pick the unit that turns a red id green / diagnosing-bugs
                          exit 2 ──► charter-without-list path, or a decision-list item
 /goal evaluator ◄── reads the pasted output, last line `verdict: …`
```

Production failure per path, and its handling: stale local base ref → false
DONE (handled by the one fetch-then-run instruction; residual risk, the
runner prints the SHA); setup hits the network and fails → exit 2, not a red
product; a check needs secrets absent from a clean checkout → red with its
tail showing why (charter should make such a measure `owner`, see Out of
Scope); disk full on worktree add → exit 2.

Security: the runner executes commands from a committed file with the
caller's privileges and outside `run-guard.sh`'s view. Mitigations: the list
is written attended and merged by the owner (charter step 5), D2 parks any
unattended edit, A11 makes an edit visible. The runner prints check output
tails; a check that echoes a secret would surface it, as running it by hand
would today.

**2. Code quality.** One file, no options beyond `<ref>`, no config. Error
handling at the trust boundary (the JSON list) is explicit and exits 2 with a
reason. The owner rule for scripts that kill processes or remove worktrees
applies: `/cso` and `/adhd` review the file before it merges (ticket 01).

**3. Tests.** Coverage diagram:

```text
 bin/acceptance
 ├─ ref resolution ............ [T8 unknown ref] [T3 older ref]
 ├─ worktree add/remove ....... [T4 removed] [T4 kept + warning]
 ├─ list read @ref + validate . [T3] [T8 missing, invalid, dup id, owner-only]
 ├─ setup ..................... [T5 ok] [T5 fails → exit 2]
 ├─ check run ................. [T1 pass/fail] [T6 timeout] [T7 straggler]
 ├─ clean checkout ............ [T3 dirty main invisible]
 └─ output + exit ............. [T1 NOT DONE] [T2 DONE] [T5/T8 ERROR]
 prose callers ................ [test_skills: names bin/acceptance; old phrase gone]
```

No E2E beyond this: the runner is the e2e surface. No eval: the evaluator's
reading of the verdict is not testable here.

**4. Performance.** Per merge: one worktree (copy of the tree, seconds), one
`setup` (bun install from cache: seconds; `npm ci`: up to a minute), then
the checks in sequence. Worst case is `n × timeout` (ten hung checks = 100
min), bounded and reported. Disk: one transient checkout with its
`node_modules`, removed at the end. No loops over unbounded input.

**Failure modes with no test and no handling and silent:** none. The stale
ref case has handling (instruction) but no runner test; flagged as residual.

**Worktree parallelization.** Lane A: 01 (`skills/autopilot/bin`, `tests`,
`skills/autopilot/SKILL.md` run + charter sections). Then Lane B: 02
(`skills/autopilot/SKILL.md` charter dry run, `skills/autopilot/T3.md`) and
Lane C: 03 (`~/.claude/skills/fable-prompt-engine`), disjoint, in parallel
after 01 merges.

## Out of Scope

- **Lockfile detection** for dependency install: the explicit `setup` field
  covers every stack, detection would cover some.
- **Parallel checks, a `--json` output mode, a `--list <file>` override, a
  `--keep` flag:** no caller needs them.
- **Fetching inside the runner:** the runner stays offline; callers fetch.
- **Secrets in the clean checkout** (`.dev.vars`, `.env`): the runner copies
  nothing. A measure that needs live secrets is an `owner` check or uses a
  local fake; that is a charter decision.
- **Judging whether a check tests its measure as worded:** stays with the
  closing reviewer and the merge gate's review.
- **Any tracker, frontier or ticket logic** (commit 4b43dfc's lesson).
- **Gitignoring `.claude/worktrees/` in target repos:** the owner's existing
  convention; a kept checkout shows as `?? .claude/` until removed.
- **Step-number references** ("step 6 of `/autopilot run`") — candidate 6.

## Glossary and ADR proposals

- **Acceptance list** — the charter's Success measures written as checks; the
  run's definition of done. _Avoid_: tests.json, done list.
- **Acceptance check** — one entry of the acceptance list: a command that
  exits 0 when its measure holds, or `owner` when only the user can confirm
  it. _Avoid_: acceptance test (it may not be a test).
- **Verdict** — the acceptance runner's last line: DONE, NOT DONE or ERROR.
- No ADR. None of the decisions meets all three of `domain-modeling`'s tests:
  the list shape and the runner are cheap to change, and the clean-checkout
  rule is already stated in e38126d.

## Dependencies on other candidates

- **Depends on candidate 3 (`hard-stops`):** D2's "a PR that edits the
  acceptance list parks" is a hard-stop-shaped rule; if candidate 3 has made
  `run-guard.sh` and one list the single definition, D2 goes there. Also
  worth candidate 3's note: commands run by `bin/acceptance` are invisible to
  `run-guard.sh`.
- **Depends on candidate 6 (`named-steps`):** T3.md cites "step 6 of
  `/autopilot run`"; leave the citation as is here and let candidate 6 rename
  it. The new test_skills assertions follow candidate 6's consistency style
  if it lands first.
- **Touches candidate 2 (`ask-module`):** the closing list and decision list
  formats are its; this spec only feeds the runner's owner rows into the
  closing list.
- **Touches candidate 1 (`role-policy`):** T3.md's "closing check on the
  independent code review route" stays; route resolution is candidate 1's.

## Further Notes

- Unverified: the Haiku `/goal` evaluator's reading behaviour (no access);
  whether T3's Codex orchestrator's host has `python3` on PATH (it does on
  this Mac, which is the only host today).
- Line numbers above were verified against HEAD e38126d.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Build record

| Ticket | Role | Route | Base | Dispatch | Candidate | Result |
|---|---|---|---|---|---|---|
| 01 | TDD worker | claude sonnet | f781193 | native Agent | 63387b3 | 19 red as intended |
| 01 | builder | codex gpt-6.2-sol medium | 63387b3 | acceptance-runner-01-build-r1 (T3) | 94dfdff | merged c061c3a, 288, tests/ untouched; runner 70 lines |
| 02 | orchestrator (Lite) | session | c061c3a | direct, test-first | 1cae351 | 289; GLOSSARY terms from the spec |
| cso + adhd | owner-rule reviews | claude sonnet / opus | c061c3a | acceptance-cso-c061c3a, acceptance-adhd-c061c3a (T3) | c061c3a | 5 fixed, 4 listed for owner (review-debt 26) |
| code-review + fix r1 | orchestrator | session | 9546e1c | direct, test-first | 87c82f0 | prose + runner fixes; 296 |
| review / fix r2 / r3 | independent code review + orchestrator | claude claude-sonnet-5-5 | 87c82f0 | pr14-review, pr14-recheck-r2 (T3) | 78fa27b | NOT CLEAN x2, fixed test-first; 305 |
| recheck r3 | independent code review | claude claude-sonnet-5-5 | f80068d | pr14-recheck-r3 (T3) | 78fa27b | CLEAN; PR #14 merged as aadfd40 |
