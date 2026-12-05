# Spec: `/autopilot audit`, a ponytail audit on one or two models

**Status:** ready-for-agent (D1 and D2 settled 2026-12-03). post-review-fixes merged (PR #21). Build after `.scratch/security-review/spec.md` merges: both edit `SKILL.md` and `tests/test_skills.py`.

Source: candidate 7 (`audit-route`), added after the six architecture candidates and
planned 2026-12-03 at HEAD `e38126d` with `/autopilot plan --auto-grill` (Pocock and
gstack only; no pstack). It uses the vocabulary of candidates 1 (`role-policy`), 2
(`ask-module`) and 6 (`named-steps`), and assumes their pending owner decisions go the
recommended way.

## Problem Statement

The owner often runs ponytail's `ponytail-audit` (whole repo) and `ponytail-review`
(one change) by hand: on brownfield repos, many of them not set up for autopilot, and
after long work sessions. One audit is one model's opinion. To get a second opinion
today, the owner opens a second T3 thread on another model (for example Codex
`gpt-6.2-astra` next to Claude Opus), runs the same skill, and compares the two
reports by eye. Nothing makes sure the two sessions don't see each other's output,
nothing merges duplicate findings, and nothing shows which findings both models
reached. That agreement is the most useful signal two auditors can give.

Autopilot has no place for this:

- `/autopilot architecture` files findings for triage, but only Pocock
  `improve-codebase-architecture` findings and only on one model.
- Build's independent review and T3's `heavy-review` stage are gates inside a build.
  They aren't commands the owner runs.
- The `## Skill routing` block gives "code review" to Pocock `code-review`. That is a
  review against a spec and the repo's standards. Ponytail reviews quality (bugs,
  security, load, missing tests, speed, lean), and no line in the block mentions it.

## Solution

A new attended command, **`/autopilot audit [scope] [--with <model>]`**
(settled, D1):

- **Scope picks the skill.**
  - No scope, or an existing path: `ponytail-audit` of the whole repo or that path.
  - A git ref, a range, a PR number or URL, or the word `uncommitted`: `ponytail-review`
    of that change.
  - The first line of output names the skill, the scope, the base and head SHAs, and
    the model or models, so the owner can stop a wrong guess.
- **One model by default.** The audit runs on the `audit` stage route, which inherits
  `heavy-review` (Opus on this machine).
- **`--with <model>` adds a second session** on another model, for example
  `--with astra`.
  - Both sessions run in parallel, each read-only, and neither sees the other's
    output.
  - One merge step then dedupes their findings, marks each finding **both**, **A**
    or **B**, ranks agreed findings first within each severity group, and renumbers
    them so "fix 2 and 5" still works.
  - Where the two disagree on severity, both severities are shown (D3).
- **Works in any git repo,** with or without autopilot setup. The only requirements
  are the ponytail plugin and git.
- **Filing is optional.** When the repo has an issue tracker
  (`docs/agents/issue-tracker.md`), one closing question offers to file the findings
  for `/autopilot triage`, the way `/autopilot architecture` files its candidates.
  Without a tracker, the report in the chat is the whole output.

## User Stories

1. As the owner, I want `/autopilot audit` with no arguments to audit the whole repo with ponytail-audit, so that a brownfield checkup is one command.
2. As the owner, I want `/autopilot audit src/billing` to audit only that path, so that a big repo audit can stay focused.
3. As the owner, I want `/autopilot audit main` to review everything my branch changed since `main` with ponytail-review, so that I can check a long work session.
4. As the owner, I want `/autopilot audit uncommitted` to review my uncommitted changes, so that I can check work before committing it.
5. As the owner, I want `/autopilot audit #123` or a PR URL to review that PR, so that I can audit someone else's change.
6. As the owner, I want the first line to say which skill, scope, SHAs and models it picked, so that I can interrupt a wrong guess before tokens are spent.
7. As the owner, I want a scope that is both an existing path and a ref to resolve to the path and say so, so that the choice is predictable.
8. As the owner, I want `--with astra` to run a second, independent session on Codex `gpt-6.2-astra` alongside the default Opus session, so that I get two models' opinions in one command.
9. As the owner, I want the two sessions never to see each other's output, so that agreement between them means something.
10. As the owner, I want duplicate findings merged into one, so that I don't read the same bug twice.
11. As the owner, I want every merged finding marked as found by both or by one (and which), so that I know where to look first.
12. As the owner, I want agreed findings ranked first within each severity group, and nothing dropped for being found by one, so that agreement ranks findings without hiding any.
13. As the owner, I want a severity disagreement shown as both severities, with the finding placed in the higher group, so that I make the call with the evidence in front of me.
14. As the owner, I want the merged findings numbered once across all groups, in ponytail's four-part format, so that I can reply "fix 2 and 5" as I do after a single audit.
15. As the owner, I want both sessions' `Not checked:` lines kept, so that I see what neither auditor read.
16. As the owner, I want the audit to work in a repo with no autopilot setup, no tracker and no routing block, so that I can use it on any brownfield checkout.
17. As the owner, I want the audit to change no files, so that it is safe to run in the middle of my own work.
18. As the owner, I want the report to note if HEAD or the working tree changed while the audit ran, so that I know when a finding may be stale.
19. As the owner, I want a clear install command when ponytail is missing, instead of a silent fallback to another review skill, so that I know why it stopped.
20. As the owner on plain Claude Code without T3, I want `--with sonnet` to run the second session as a Claude subagent, so that the command still works outside T3.
21. As the owner on plain Claude Code, I want `--with astra` to say it can't reach a Codex model there and run the single audit, so that I'm never told I got two models when I didn't.
22. As the owner, I want `--with` naming the same model as the primary to run one session and say so, so that I don't pay twice for one opinion.
23. As the owner, I want `routes set audit to <model>` to change the default auditor, so that the auditor follows the same route editor as every other role.
24. As the owner in a repo with a tracker, I want one closing question offering to file the findings for triage, with a recommended answer, so that the findings outlive the session if I want them to.
25. As the owner, I want filed findings to use `/autopilot architecture`'s filing shape (one parent issue, one `needs-triage` sub-issue each, with the agreement mark), so that `/autopilot triage` handles them like any other finding.
26. As the owner, I want `/autopilot help` to route "audit this repo" and "second opinion on my change" to `/autopilot audit`, so that I can find the command.
27. As the owner, I want the routing block to separate Pocock `code-review` (spec and standards, inside build) from the ponytail audit (quality, run by hand), so that "review my PR" in a set-up repo still has one owner per job.
28. As a maintainer, I want a test that `skill ponytail-audit` and `skill ponytail-review` resolve when the plugin is installed and skip when it isn't, so that a ponytail upgrade that renames a skill is caught like any other pack.
29. As a maintainer, I want `audit` and `--with` covered by the subcommand and flag consistency checks, so that the help table, README and argument hint can't drift.
30. As a T3 orchestrator, I want each audit session dispatched with `delegate_task` in the shared checkout, so that a review of uncommitted changes sees the working tree.

## Implementation Decisions

### The module: `/autopilot audit` (a new section in the autopilot skill)

**Interface,** meaning everything a caller (the owner) must know:

- `/autopilot audit [scope] [--with <model>]`, attended.
- It is read-only. Its output is a numbered report in ponytail's format. When the
  owner accepts the closing question, it also files tracker issues.
- **Errors:**
  - ponytail is missing: print the install command and stop;
  - the scope resolves to nothing: say so and stop;
  - the `--with` model can't be reached: say so and run one session;
  - one of two sessions fails: give the other's report, marked single-model, with the
    failure reason.

**Implementation,** hidden behind that interface. Four internal steps, each a bold
step name so other prose can cite it (candidate 6):

1. **Scope.** Resolve the argument, in order:
   - empty: the whole repo, `ponytail-audit`;
   - an existing path: `ponytail-audit` of that path, with a note when it is also a ref;
   - `uncommitted`: `ponytail-review` of the working tree;
   - a PR number or URL: `ponytail-review` of that PR;
   - anything `git rev-parse --verify` accepts: `ponytail-review` of `<ref>...HEAD`;
   - otherwise: stop.

   Record the HEAD SHA and a hash of `git status --porcelain`. Resolve the skill with
   the skill's `skill()` helper, which gains one glob for the ponytail plugin cache.
   Print the one-line plan.
2. **Dispatch.** Resolve the `audit` route, plus the `--with` target if one was given.
   - **One target:** run the ponytail skill in this session when the route matches
     the session's model (T3's rule: run compatible stages in the owning session).
     Otherwise run it in one fresh delegate.
   - **Two distinct targets:** two fresh delegates in parallel, both briefed alike:
     the skill path, the resolved scope, "read-only: change no files, report only",
     "return the report verbatim". The orchestrator does not audit, so the merge is
     never biased toward a report it wrote itself.
   - **T3 adapter:** `delegate_task` with `role: review` and `isolation: shared`.
     Shared is the parent checkout, so uncommitted edits are visible; a worktree
     would drop them. A Codex child reads the skill file by path.
   - **Claude-native adapter:** two Agent subagents with `model`. A `--with` target
     with no Claude form doesn't resolve here: report it and run one session.
     Candidate 1's adapter rule is "run on the session's model and name the gap".
     That rule is wrong here, because a second session on the same model is not a
     second opinion.
   - **Same target twice:** both routes resolve to the same provider and model, so
     run one session and say so.
3. **Merge** (two reports only). The orchestrator:
   - pairs findings that point at the same code (same file, overlapping lines) and
     the same problem;
   - marks each finding `both`, `A` or `B`, where A and B are named by model in the
     report header;
   - places each finding in the higher of its two severity groups and shows both
     severities when they differ;
   - orders each group (Must fix, Should fix, Nice to have) with `both` first;
   - renumbers across groups;
   - keeps the fuller of the two texts for each part, and notes where the two Fix
     lines differ;
   - keeps both `Not checked:` lines;
   - gives a combined `Verdict:` line, plus each session's `Lean:` line as written,
     because the two overlap and can't be summed;
   - compares HEAD and the status hash with step 1's record and adds a stale note
     if either changed.

   The merge is judgment, not parsing, so it is prose for the orchestrator to
   follow. There is no script.
4. **File** (only when the repo has `docs/agents/issue-tracker.md`). One ask
   (candidate 2's interface):

   > ask: File these findings for `/autopilot triage`? (recommended: file every Must
   > fix and every `both` finding: those are the ones worth a ticket; the rest stay in
   > this report)

   Answers: all, the recommended set, a list of numbers, or none. Filing follows
   architecture's **File** step, with these differences:
   - the parent is titled `Audit <YYYY-MM-DD>: <scope>`;
   - each sub-issue body is the finding's four parts, plus `path:line` and its
     agreement mark;
   - the label is `bug` for Must fix and `enhancement` otherwise, plus `needs-triage`;
   - there are no Mermaid diagrams and no `Blocked by:` order, because ponytail
     findings are independent.

### Routes

- **A new stage row `audit`** in the T3 guide's stage table. It inherits
  `heavy-review`, and its work is "a ponytail audit or review run by hand". That
  reuses the existing stage-route seam; it isn't a new seam.
  - `routes set audit to <model>` changes the default auditor.
  - Under the Claude-native adapter, the stage resolves through its inherited role,
    as candidate 1's `## Roles` says.
- **`--with <model>` is a run override for the second session only.** There is no
  saved second route, because the T3 guide's rule is "a route entry never schedules
  a stage", so a second session is opted into per run.
  - Under T3, the shorthand resolves first to a target already in the routes file,
    with its saved options. `astra` matches `codex gpt-6.2-astra
    reasoningEffort=high` on this machine. Otherwise it goes through the T3 guide's
    unambiguous-shorthand rule.
  - Under Claude native, only Claude aliases resolve.

### Cost guard

- The second session is opt-in per run.
- No third model call: no arbiter (D3).
- The one-line plan names the models before anything is dispatched, so the owner can
  stop it.
- ponytail-audit already bounds itself: it goes deep where mistakes cost most, and
  reports at most 20 findings.
- No confirmation prompt beyond that. The command is attended, and the owner asked
  for it.

### Other review skills: no plug-in seam

- The module names ponytail directly. One adapter would make a pluggable review-skill
  seam hypothetical, not real.
- Pocock `code-review` has a different output shape (two separate axes, deliberately
  never merged, and it needs a spec).
- gstack `/review` is "Not used here".
- gstack `/codex` already gives its own cross-model second opinion on its own review
  format.
- When the owner wants a second skill paired the same way, that second adapter makes
  the seam real, and that is when to cut it.

### Callers and copies updated

| Where | Change |
|---|---|
| Autopilot skill, argument hint | adds `audit` and `--with <model>` |
| Autopilot skill, `skill()` helper | one more glob: the ponytail plugin's skills directory |
| Autopilot skill, help table | one row: "Audit a repo or a change for bugs, risk and bloat, optionally on two models → `/autopilot audit`" |
| Autopilot skill, own-rules sentence; CLAUDE.md "Working in this repo"; README opening | adds "two-model audit" (D2) |
| Routing block template | "Code review → code-review" gains "· quality audit (bugs, security, load, lean) → ponytail-audit / ponytail-review, or `/autopilot audit` for two models" |
| T3 guide stage table | adds the `audit` row |
| README commands table and options | adds the `audit [scope]` row and the `--with <model>` bullet |
| Tests | see Testing Decisions |

### Self-accepted grilling answers (none creates a seam, deletes a command or flag, or contradicts ADR-0001 or the CLAUDE.md rule)

1. **Command, or only a stage route?**
   - Choice: a command (with D1).
   - Why: a stage route alone schedules nothing, and the owner wants a thing to run
     by hand.
2. **Works without setup?**
   - Choice: yes. It skips build's setup check, needs no routing block, and files
     only when a tracker exists.
   - Why: the owner runs it on brownfield repos.
3. **Scope mapping?**
   - Choice: path or empty goes to audit; ref, PR or `uncommitted` goes to review;
     path wins a tie.
   - Why: it mirrors each ponytail skill's own "what the user names" rule.
4. **Default with no scope?**
   - Choice: the whole repo.
   - Why: the command is called audit. "After a work session" is `audit main` or
     `audit uncommitted`.
5. **Report destination?**
   - Choice: the chat, numbered; the tracker only when filed.
   - Why: the owner's next move is "fix 2 and 5" in the same session. An HTML file in
     the scratchpad adds a file nobody keeps, and writing into a brownfield repo
     isn't wanted.
6. **How the second route is opted into?**
   - Choice: the `--with` flag only.
   - Why: "a route entry never schedules a stage" (T3 guide).
7. **Without T3?**
   - Choice: Claude subagents, and Claude models only. No `codex exec` path.
   - Why: that would be a third harness adapter. The owner asked for T3, and
     gstack `/codex` already exists for a Codex second opinion outside T3.
8. **Same model twice?**
   - Choice: one session.
   - Why: agreement between two samples of one model is weak evidence and costs
     double.
9. **Who merges?**
   - Choice: the orchestrator, which ran neither audit when there are two.
   - Why: a fresh merge agent would cost a third model call for a job the
     orchestrator can do without bias.
10. **Read-only enforcement?**
    - Choice: the brief, plus the status-hash check.
    - Why: T3 has no read-only runtime mode. Its narrow modes pause for approval
      instead. Both ponytail skills already say "changes no code".
11. **Install ponytail when missing?**
    - Choice: no. Print `claude plugin marketplace add DietrichGebert/ponytail &&
      claude plugin install ponytail@ponytail` and stop.
    - Why: the plugin registers a SessionStart hook that changes every session, so
      the owner should add it on purpose.
12. **Part of build or run?**
    - Choice: no.
    - Why: build already has `code-review`, the independent review and `/cso`. This
      is the owner's tool. A later harden step could call it, but that is out of
      scope.
13. **Stage route parent?**
    - Choice: `heavy-review`.
    - Why: it is judgment-heavy. On this machine it gives Opus, the owner's example
      primary.

### Engineering review (gstack `/plan-eng-review`, applied by the planner)

- **Scope challenge.**
  - What exists already: the ponytail skills (the audit itself), the T3 stage table
    and route editor (routing), `delegate_task` shared isolation (parallel read-only
    sessions), architecture's **File** step (filing) and candidate 2's ask (the
    closing question).
  - What is new: one SKILL.md section (about 25 lines), one stage row, one glob,
    and table rows.
  - About 6 files change, with no new script or service, so this is under the
    complexity gate.
- **Architecture.**
  ```
  scope ─► Scope ─► skill + SHAs ─► Dispatch ─┬─► session A (audit route) ─┐
                                              └─► session B (--with)      ─┴─► Merge ─► report ─► File? ─► tracker
  ```
  One realistic failure per path:
  - **Scope:** a branch named like a directory. Path wins, and the plan line says so.
  - **Dispatch:** a Codex child can't find the skill because the plugin version
    changed. The brief carries the path `skill()` resolved at dispatch time.
  - **Dispatch:** a child edits files anyway. The status hash catches it, and the
    report says so.
  - **Merge:** two findings on the same lines that are really different bugs. Pairing
    needs the same problem as well as the same place; when unsure, keep both.
  - **File:** no tracker. The closing question is skipped.
- **Code quality.**
  - It reuses architecture's **File** step instead of copying it.
  - It adds no Models-table row (candidate 1 deletes that table) and no arbiter call.
- **Tests.** See below.
- **Performance.**
  - Two sessions in parallel take about as long as one.
  - Tokens are about double with `--with`, which is opt-in.
  - The merge costs one orchestrator turn over at most 40 findings.
- **NOT in scope:** listed below.
- **Parallelization:** sequential. Every ticket edits the same skill section.

## Testing Decisions

- **What a good test is here.** Structure and behaviour invariants, not phrases (the
  style of candidate 6): a helper resolves, lists agree, and a row exists in the
  right table.
  - Prior art: `tests/test_skills.py`, with its installed-skill lists and the
    `section()` split.
  - Prior art: `tests/test_run_guard.py`, which runs a shell artifact for real.
- **New and changed tests:**
  - **`skill()` resolves ponytail.** Extract the `skill()` line from SKILL.md, run it
    in bash with `skill ponytail-audit` and `skill ponytail-review`, and assert that
    each prints a path ending in `/<name>/SKILL.md`. Skip when no ponytail plugin
    cache exists, as the pstack tests do.
  - **Installed check.** Add a `PONYTAIL = ["ponytail-audit", "ponytail-review"]`
    list beside `PSTACK_SKILLS`, so `test_skill_md_names_every_routed_skill` covers
    it, with an installed check that skips when the plugin is absent.
  - **Subcommand and flag agreement.**
    - If candidate 6 has landed, its checks cover `audit` and `--with` (hint ↔
      section ↔ help row; hint ↔ README).
    - If not, add `"audit"` to `test_help_routes_every_subcommand`'s tuple, and
      assert `--with` appears in both the argument hint and README.
  - **Stage row.** The T3 guide's stage table has a row whose first cell names
    `audit` and whose second cell is `heavy-review`.
  - **Read-only.** The `/autopilot audit` section never names a write command
    (`gh pr merge`, `git commit`, `git push`). Filing goes through the tracker doc
    instead.
- **Each new test fails first** against HEAD `e38126d`. Mutation check: back up the
  file to the scratchpad, remove the glob or the row, see red, then copy the backup
  back.
- **Manual proof,** recorded in each ticket's PR:
  - `/autopilot audit` on this repo in plain Claude;
  - `/autopilot audit main --with astra` in T3, showing both delegates' task IDs,
    targets and the merged report with agreement marks;
  - `/autopilot audit` in a brownfield repo with no `docs/agents/`, showing no
    closing question.
- **Gate:** `python3 -m pytest -q` (76 passed at planning time) stays green.
- **No deployed-only boundaries.** This is prompt text and local tests.

## Out of Scope

- A pluggable review-skill seam (Pocock `code-review`, gstack `/review`, `/cso`,
  `/health`) until a second skill is wanted.
- A `codex exec` adapter for plain Claude Code.
- Calling the audit from `build`, `run` or `harden`.
- Saving the report to a file, or rendering HTML.
- An arbiter ruling on severity (D3).
- Installing ponytail from `/autopilot setup`.
- `ponytail-debt` and `ponytail-gain`, which are ledgers and displays, not audits.

## Further Notes

### Decision list (pending owner; planning assumed each recommendation)

**D1 · human** · waits: every ticket
Add the owner-facing command `/autopilot audit [scope] [--with <model>]`: ponytail-audit
or ponytail-review chosen by scope, on the `audit` stage route, plus an independent
second session when `--with` is given, merged with agreement marks.
➡️ Yes, named `audit`, not `review`: "review" would collide with the routing block's
"Code review → code-review" and the "Not used here: /review" line, while "audit"
covers both ponytail skills.
Reply 👍 to accept, or write your answer.

**D2 · human** · waits: ticket 04
The two-model audit (independent sessions, agreement merge, optional filing) becomes
one of autopilot's own rules, named in SKILL.md's opening, CLAUDE.md's "Working in
this repo" list and the README opening.
➡️ Yes: no pack does it. ponytail runs one session. gstack `/codex` compares models
only for its own review format through the Codex CLI, and `/review` is "Not used
here". This touches the CLAUDE.md rule "add a rule to SKILL.md only when no pack skill
does the job".
Reply 👍 to accept, or write your answer.

**D3 · human** · waits: nothing (ticket 02 builds the recommendation; the alternative adds one arbiter call per disputed finding)
When the two auditors put one finding in different severity groups, show both
severities and place the finding in the higher group. Don't send it to the arbiter.
➡️ Yes: the command is attended and only reports. The owner decides what to fix, so
an arbiter's ruling would cost a third model call and decide nothing. ADR-0001's
"disputed findings go to the arbiter" is about a builder disputing a reviewer inside a
run; flagged in case you read it more broadly.
Reply 👍 to accept, or write your answer.

### Dependencies on other candidates

- **Depends on candidate 1 (`role-policy`):** the Claude-native adapter and
  `## Roles` resolve the `audit` stage through `heavy-review`.
  - Ticket 01 is blocked by role-policy ticket 01.
  - Without it, today's skill has no Claude-side route for `heavy-review`, only the
    Models table.
  - The audit departs from one of candidate 1's adapter rules: a `--with` target with
    no Claude form doesn't fall back to the session's model.
- **Depends on candidate 2 (`ask-module`):** the closing question is an `ask:` call
  site, and D3 is about not calling candidate 2's arbiter.
  - If ticket 03 lands before ask-module ticket 01, write it as one AskUserQuestion
    with the recommended option first; ask-module's conversion then picks it up.
- **Depends on candidate 6 (`named-steps`):** its subcommand and flag consistency
  checks cover `audit` and `--with`.
  - The section's steps are bold names, and filing cites architecture's **File** by
    name.
  - If candidate 6 deletes `--effort` first, the README options list shrinks under
    this change. That is a text conflict only.
- **Candidates 3, 4 and 5:** no overlap. The audit runs no hard-stop command, has no
  acceptance check and doesn't touch the verify skill.

## Glossary and ADR proposals

- **Audit:** a read-only quality report on a repo, a path or a change, written by
  ponytail in one or two independent sessions. _Avoid:_ code review, which is Pocock's
  spec-and-standards review inside build.
- **Agreement:** whether a merged audit finding was reached by both sessions or by
  one. It orders findings and never filters them. _Avoid:_ consensus, vote.
- **No ADR.** The command is cheap to reverse, so it fails `domain-modeling`'s
  hard-to-reverse test. D1–D3 are recorded here and in the commit messages.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Comments

- 2026-12-03: Settled D1: 👍, add `/autopilot audit [scope] [--with <model>]`, named `audit`.
- 2026-12-03: Settled D2: 👍, the two-model audit becomes one of autopilot's own rules.
