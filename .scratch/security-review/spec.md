# Spec: Claude's `/security-review` replaces `/cso`; guard patterns; retrospective rules

Status: ready-for-agent

Source: `/autopilot triage` on 2026-12-03, owner-approved, of review-debt 28, 29 and 30. They share `SKILL.md` and its tests, and 28 needs the new security review before it can merge, so they are one group (one spec, one PR) with edges. Each ticket's source issue is the contract for its behaviour:
- review-debt 30 (gstack removed `/cso`): option (b), with Claude Code's built-in `/security-review` as the replacement;
- review-debt 29 (rule changes from run `pocock-orchestration-2026-12-03`'s retrospective), all eight items;
- review-debt 28 (the guard lets some guarded commands through), items 1–5. Items 6 and 7 are `ready-for-human` and go to the architecture plan.

## Problem Statement

1. **Every security check parks.** The pinned gstack (1.103.2.0) has a `/cso` whose search helper fails every time, so every `/cso` run is partial and every PR that triggers build's **Security** step parks. gstack 1.107 removed `/cso` entirely ("a plain audit request finds more"), so upgrading deletes the tool the step calls and turns the suite red.
2. **The run guard lets some guarded commands through** (review-debt 28 items 1–5). This repo is public, so the spellings are not written here. They are in the issue's sources.
3. **The last run paid for eight gaps in its own rules** (review-debt 29): missed restatements, a reviewer's suggested fix taken as permission, doubts handed to reviewers, script exits with no reason, one security audit per ticket, attack detail in public places, the fixer cap counting the wrong fixers, and an undefined "adds no code".

## Solution

One spec, three tickets, one PR. The edges and build's collision rule decide the order:

| Wave | Tickets | Why |
|---|---|---|
| 1 | 01 `/security-review` replaces `/cso` · 03 guard patterns | They share no files (03 touches only `run-guard.sh` and `tests/test_run_guard.py`), so they run in parallel. |
| 2 | 02 retrospective rules | Shares `SKILL.md` and `tests/test_skills.py` with 01 (collision). |

## User Stories

1. As an owner, I want a PR that triggers the security check to be able to merge when the audit finds nothing, so that runs stop parking on a broken helper.
2. As an owner, I want the security check to run on a tool that is installed and maintained, so that a pack upgrade doesn't delete it.
3. As an owner, I want a security review that failed to see the diff to count as NOT ASSESSED, never clean.
4. As an owner whose PR merges into a branch that isn't the default, I want the security review to read that PR's diff, not the diff against the default branch.
5. As an owner, I want the merge gate's security line to name one status format that a reviewer writes and the lead checks.
6. As an owner reading a public PR, review or tracker file, I want security findings about the guard or the runner to show only their ID, severity and file:line.
7. As an owner, I want one security review per PR, at the head, not one per ticket.
8. As an owner on a Codex review route, I want the same security review in plain words, so that the route still works.
9. As an owner, I want the guarded commands in review-debt 28 items 1–5 blocked while a run is active.
10. As an owner, I want `run-guard.sh status` output unchanged, so that setup and launch read it as before.
11. As a run lead, I want a fix or rule change to come back with every other sentence that states it, so that a recheck doesn't find the sibling.
12. As a run lead, I want a reviewer's suggested fix treated as evidence, never as permission to `--force`, delete or kill.
13. As a reviewer, I want builders to settle their own doubts with a test or a one-line reason before review.
14. As an owner, I want every nonzero exit of a run script to say why.
15. As an owner, I want the five-fixer cap to count only fixers dispatched after the PR exists.
16. As a reviewer, I want "adds no code" defined, so that the TDD exemption is checkable.

## Implementation Decisions

- **Security review (01).**
  - Build's **Security** step runs Claude Code's `/security-review` instead of gstack `/cso`. It keeps its triggers (a Heavy ticket, or a diff touching auth, payments, email or secrets), re-decides at every head, uses the review route selected under `## Roles`, and parks on anything but clean without calling the arbiter. The launcher, run-ID and helper-failure rules go.
  - **Invocation, proved by the spike (2026-12-03):** in a private clone of the repo, check out exactly the head SHA, then point `origin/HEAD` at the PR's base branch (`git remote set-head origin <base>`), then run `claude -p --model <review route's Claude target> --allowedTools "Bash(git:*)" Read Grep Glob -- "/security-review"`. A private clone, because `refs/remotes/origin/HEAD` is shared by every worktree of the main checkout. `/security-review` diffs only against `origin/HEAD...`.
  - **Status line** (autopilot's own, because `/security-review` prints none): the reviewer writes `Security review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)` as the first line of its result.
    - **CLEAN:** the output says no vulnerabilities were found, and it contains no shell or git error.
    - **NOT ASSESSED:** any shell or git error in the output, an empty output, or a nonzero exit. The spike saw `/security-review` print `Shell command failed …` and exit 0 when `origin/HEAD` was missing.
    - **FINDINGS:** anything else.
  - **Codex route:** a reviewer on a non-Claude route can't run `/security-review`. It gets a plain request to audit the diff between the merge-base and head for security problems, with the same status line. This matches gstack's measurement that a plain request finds more than `/cso`.
  - **Merge gate:** the security line requires **CLEAN** for the head. Findings report each one's ID, severity and file:line only; the attack and fix stay in the private result (review-debt 29 item 6, extended to `/adhd` and review findings about a guard or runner script, everywhere the lead writes; each reviewer brief carries the sentence).
  - **One security review per PR, at the head** (29 item 5). A spec's machine rule that names a file is met by the PR-head review. `/adhd` stays per ticket.
  - Every restatement agrees: the routing block (SKILL.md and CLAUDE.md), T3.md's stage row (`cso` → `security-review`) and its Security dispatch, README and docs diagrams and tables, `docs/reference.md`, GLOSSARY if it names the step.
  - `/security-review` is built into Claude Code, not a pack skill, so it does not join the suite's installed-skills list; `cso` leaves it. The `/cso` launcher tests go.
- **Guard patterns (03).** Fix the pattern table and the matching loop for review-debt 28 items 1–5. No category is added, so `status` output stays byte-identical. One blocked-list test case per finding in `tests/test_run_guard.py`. Every new or changed exit path prints one line saying why (29 item 4).
- **Retrospective rules (02).** Review-debt 29 items 1, 2, 3, 4, 7 and 8, each placed where the issue says (`CLAUDE.md` "Working in this repo", `## Roles` **Attempts**, build's **Build** step, the fixer cap, the TDD exemption).
- **Machine rule.** 03 changes `run-guard.sh`, a script that kills or removes nothing but enforces the hard stops. It gets an `/adhd` review per ticket and the PR-head security review. Findings are fixed in this PR or listed for the owner.
- **Citations.** Steps are cited by name. Grep README, GLOSSARY and docs/ for restatements of every changed rule before pushing.

## Testing Decisions

- Prose behaviours (01, 02) are tested through `tests/test_skills.py`. Each rule gets a test that fails when it is deleted. Back the file up to the scratchpad for the mutation check; never `git checkout --`. Expected strings are lowercase.
- 01's tests check: the Security step names `/security-review` and the private-clone `origin/HEAD` setup; the status line's three values and NOT ASSESSED's error rule; the merge gate requires CLEAN; no `/cso` or `gstack-cso` remains in skills, README, docs or CLAUDE.md; T3's `security-review` row inherits the selected review route.
- 03 is tested through `tests/test_run_guard.py`, about 20 s, run only when the script changes. The test cases hold the spellings; PR bodies, commit messages and this tracker do not.
- Prior art: `test_t3_cso_stage_row_inherits_the_review_route_and_names_the_security_step` (to be replaced) and the blocked-list cases in `tests/test_run_guard.py`.
- Set `TMPDIR` outside any checkout, because the run guard is live. The full suite runs once before the push.
- There is no deployed environment.

## Out of Scope

- Review-debt 28 items 6 and 7 (the guard outside a repository; tools other than Bash): the architecture plan.
- Upgrading gstack and editing the owner's global CLAUDE.md: the owner approved both for after this PR merges; they are machine-wide changes made attended, not by the run.
- An own `cso` skill (review-debt 30 option c).

## Further Notes

- **Spike, 2026-12-03** (throwaway repo in the scratchpad, `claude -p --model claude-sonnet-5-5`): a vulnerable diff gave two findings (SQL injection, command injection), each with severity, confidence out of 10, file:line, exploit and fix, in about 15 s. A benign diff gave "No vulnerabilities found." in free text. With no `origin/HEAD`, it printed a shell error and exited 0.

## Tickets

- `.scratch/security-review/issues/01-security-review-replaces-cso.md`
- `.scratch/security-review/issues/02-retrospective-rules.md`
- `.scratch/security-review/issues/03-guard-pattern-gaps.md`

## Comments

- 2026-12-03, owner at triage: for this PR only, build's **Security** step follows this spec's new text on the integration branch, because the live skill still names `/cso`, which can't report clean. The merge still needs a CLEAN security review at the head.
- 2026-12-04, run notes for run pocock-orchestration-2026-12-04-0418 (approved by the owner at launch):
  - Base: `autopilot/t3-routing-followups`. No charter: the no-charter path, on this spec only.
  - Route overrides for this run: builder, fixer and the builder escalation run on Claude (`claude-sonnet-5-5`, escalation `claude-opus-5-5`); small read-only tasks run on `claude-haiku-5-5`. Reason: the Codex guard block check hasn't passed.
  - This PR's security step follows this spec's new `/security-review` text on the integration branch, not the live `/cso` text (owner, at triage). The merge still needs CLEAN at the head.
  - Public repo: guard and runner findings appear only as ID, severity and file:line.
  - Turn bound: 70.
- Run `pocock-orchestration-2026-12-04-0418` checkpoints (lead: claudeAgent `claude-fable-5-2`, effort high, T3 full-access, main checkout):
  - First turn: `run-guard.sh on` exit 0 (`run: pocock-orchestration-2026-12-04-0418, started: 2026-12-04T04:25:57Z`, `claude: registered`, seven stops). Preflight passed: setup check holds, base `autopilot/t3-routing-followups` at `112ec4c` equals origin, no charter and no acceptance list (the no-charter path on this spec), every selected harness is Claude. Integration branch `autopilot/security-review` created at `112ec4c`. Prove off (no `--prove`). pstack installed.
  - Order: wave 1 is 01 and 03 (no shared files); wave 2 is 02 (collision with 01 on `SKILL.md`, `CLAUDE.md` and `tests/test_skills.py`).
  - Wave 1 dispatched from `112ec4c`, attempt 1, both builder on claudeAgent `claude-sonnet-5-5` (run override), each with a nested TDD worker on `claude-sonnet-5-5` in the same checkout: ticket 01 clientRequestId `sr-1204-01-build-a1`, ticket 03 clientRequestId `sr-1204-03-build-a1`. Turn tally: 2.
