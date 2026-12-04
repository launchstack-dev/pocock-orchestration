# Spec: the security check works the same under Claude and T3

**Status:** resolved via PR #12
**Source:** candidate 8 (`cso-t3`), from the owner's request: "the cso skill is embedded in the autopilot skill but we haven't addressed its use with t3". Planned with `/autopilot plan --auto-grill` against HEAD e38126d, using Pocock and gstack skills only (no pstack).

## Problem Statement

Build's **Security** step (SKILL.md:249) is one sentence: "Run gstack `/cso --diff` when the diff touches auth, payments, email or secrets. Its findings go to the user and are never fixed automatically." The merge gate (:261) adds "`/cso` is clean, if it ran". That was written for one Claude session in one checkout. Under T3, and under an unattended `/autopilot run`, five things are undefined or wrong:

- **Which diff.** `/cso` v3 (`gstack-cso start --repo PATH --diff [--base REF]`, read from `~/gstack/lib/cso/cli.ts` and `snapshot.ts`) compares the base commit's tree with the snapshot of `--repo`, and that snapshot includes uncommitted and untracked files. Without `--base` it compares against `origin/main`. Three cases go wrong:
  - an integration branch cut from anything else is audited against the wrong base;
  - a stale or advanced `origin/main` puts main's own changes into the "diff", because the comparison is two-dot against the base tree, not against the merge-base;
  - a reviewer checkout at a different revision, or a dirty one, is audited instead of the candidate.

  T3's review dispatch (T3.md:62) passes base and candidate SHAs and says to "compare those commits explicitly even when the reviewer's current checkout differs". `/cso` can't do that: it only audits the checkout it is pointed at.
- **Which harness can run it.** The Claude skill (`~/.claude/skills/cso/SKILL.md`) is `cso`. Its allowed-tools contain only `~/.claude/skills/gstack/bin/gstack-cso-launcher`. In Codex the same skill is installed as `gstack-cso` (`~/.codex/skills/gstack-cso/SKILL.md`) and calls `~/.codex/skills/gstack/bin/gstack-cso-launcher`. Both paths are symlinks into `/Users/jensencarlsen/gstack/bin`, and the launcher finds its core relative to its own path, so either harness can run it. A Codex child told to run "`cso`", though, finds no skill by that name. The routes file's fallback for this stage is Codex.
- **Which model.** The Models table (:341) says "/cso (run it in an Opus subagent)", the owner's choice on 2026-11-07. The T3 stage table (T3.md:39) inherits the independent code review route, which the routes file puts on Sonnet. The same PR gets a different auditor depending on the harness.
- **What "clean" means.** `/cso` ends **complete**, **partial** or **not assessed**, with supported findings (severity critical through informational) and unconfirmed hypotheses. The gate says only "clean". A **not assessed** run (launcher missing, timeout) or a **partial** one (the 600-second static budget ran out) could be read as clean, which `/cso` itself forbids: "Never infer a clean result from setup failure."
- **Where findings go.** "Go to the user" has no path under an unattended run. "Never fixed automatically" contradicts the arbiter (:251): after "any failed Prove, review or security check" it may choose **continue**, which runs a fixer. Decision-list entries are issue comments, so on a public repo a finding's attack scenario would also be published there.
- **When it runs.** The trigger is prose ("touches auth, payments, email or secrets"). Heavy weight is "money, auth or the data model" (:178, T3.md:52). They overlap but differ, and T3 already picks the review route from "the recorded weight and the actual diff". Nothing says whether the check is re-decided when a fixer changes the head.

## Solution

One paragraph, build's **Security** step, becomes the whole definition of the **security check**. The merge gate and the arbiter cite it, and the T3 guide adds only T3 mechanics.

- **Trigger:** the PR holds a Heavy ticket, or the PR's actual diff touches auth, payments, email or secrets. Re-decide at every head.
- **Invocation:** static `--diff` only, at the PR head, in a clean checkout of exactly that SHA, with `--base <merge-base SHA>`.
- **Route:** the selected review route, so heavy-review for Heavy PRs and independent code review otherwise.
- **Clean:** **complete** with "No supported findings in the assessed scope." Anything else parks the PR.
- **Findings:** never fixed without the user. The PR parks with one decision-list entry that names findings by ID, severity and location and never carries the attack scenario. A 👍 runs one fixer, then the checks again.

Under T3 the check is a fresh delegate with its own checkout at the candidate SHA. A Codex target reads its own `gstack-cso` skill.

## User Stories

1. As the owner, I want the security check to audit exactly the PR's changes, so that a finding is about this PR and not about main moving underneath it.
2. As the owner, I want the same PR to get the same check whether Claude or a T3 Codex child runs it, so that the harness never changes what merges.
3. As the owner, I want a Heavy PR always security-checked, so that the money, auth and data-model work I flagged as risky can't slip through a missed path judgment.
4. As the owner, I want a PR whose fixer added auth code to be re-checked, so that the check follows the head, not the first candidate.
5. As the owner, I want "clean" to mean the audit finished its scope and supports no finding, so that a crashed or budget-limited audit never merges risky code.
6. As the owner, I want security findings to wait for me in every mode, including unattended runs, so that "never fixed automatically" holds under T3 too.
7. As the owner, I want one 👍 on a finding's entry to send a fixer and re-run the checks, so that approving the repair costs one reply.
8. As the owner, I want a decision-list entry to name findings without their exploit details, so that a public repo's issue comments don't disclose a vulnerability.
9. As the owner, I want unconfirmed hypotheses listed but not blocking, so that the check doesn't park PRs on open questions `/cso` itself rates low.
10. As the run lead, I want a security check that couldn't run to park only its PR, with the missing prerequisite named, so that other units keep going.
11. As the run lead, I want the check's run ID, status line and both SHAs recorded, so that the merge gate can confirm the result belongs to the current head after compaction.
12. As a T3 orchestrator, I want the security check dispatched as its own delegate with its own checkout at the candidate SHA, so that it never audits another worker's dirty tree.
13. As a T3 Codex child, I want my brief to name `gstack-cso` and its path, so that I don't look for a `cso` skill that Codex doesn't have.
14. As the owner, I want the security check on Heavy work to run on the heavy-review route, so that the model I chose for risky review audits the riskiest PRs, and `routes set cso` still overrides it.
15. As a maintainer, I want a test that fails when the installed `/cso` launcher stops accepting `--diff` and `--base`, so that a gstack upgrade can't silently break the security check.
16. As a maintainer, I want a test that fails when Codex's `gstack-cso` skill or launcher disappears (skipped where Codex isn't installed), so that the T3 fallback stays real.

## Implementation Decisions

### The module: build's Security step

In `codebase-design` terms, the **security check** is a module. Its **interface** is what callers rely on: when it runs, and a clean or not-clean result for a given head SHA. Its **implementation** sits behind that interface: the `/cso` flags, the checkout rule, the route, and the park path. Today the interface is one sentence and the implementation is spread over the arbiter, the merge gate, the Models table and the T3 stage table. Gathering it into the step gives **locality**: one paragraph to read, and one place to change when gstack changes `/cso`. The **depth** comes from a two-word interface ("clean, if triggered") over a page of `/cso` contract.

The paragraph replaces SKILL.md:249. Draft wording, which the implementer may tighten:

> **Security.** Run gstack `/cso` when the PR holds a Heavy ticket or its diff touches auth, payments, email or secrets. Re-decide at every head. Run it static only (`--diff --base <merge-base of the PR's base branch and head>`, never `--comprehensive`), on the selected review route, in a clean checkout of exactly the head SHA, because `/cso` audits the working tree it is given. Record its run ID, its first status line, and the base and head SHAs. Its findings are never fixed without the user. A result other than clean parks the PR with one decision-list entry, and the arbiter is not called:
> - the entry lists each supported finding's ID, severity and file:line, plus `gstack-cso inspect <run>` for the full report, never the attack scenario (`/cso` keeps findings out of shared ledgers);
> - the recommended answer is `/cso`'s repair. A 👍 runs one fixer with the finding, then steps from Design review onward again;
> - a **partial** or **not assessed** result names the prerequisite instead, and its recommended answer is the rerun (for a budget overrun, `--paths` covering the changed paths).

- **Merge gate line** (:261) becomes: "the security check is clean for this head, if triggered: **complete** and 'No supported findings in the assessed scope'. Hypotheses are listed, not blocking."
- **Arbiter** (:251): "After any failed Prove or review check". The security check parks instead (see the step).
- **Escalation** (:345): "a fixer round whose proof, review or security check still fails" stays. A fixer the owner approved, whose recheck still finds the issue, is a failed attempt.
- **Routing block** (:86) and the T3 precedence clause (:12, "security checks"): unchanged.

### Seam: harness (existing, candidate 1)

This change adds no seam. It uses the harness seam that candidate 1 names: the Claude-native adapter and the T3 adapter. The step above is harness-neutral. The T3 adapter (T3.md) gets only what is specific to T3:

- **Stage table** (T3.md:39): `cso` inherits the **selected review route** (like `standards-review` and `spec-review`), not independent code review. Work column: "gstack security audit when build's Security step triggers".
- **Route editor** (T3.md:16): "security review inheriting independent code review" becomes "security review inheriting the selected review route".
- **Dispatch** (one sentence added to T3.md:62's paragraph): dispatch build's Security step as a fresh delegate. It has isolation=worktree from the candidate SHA and receives the base and candidate SHAs. It verifies `HEAD` equals the candidate and the tree is clean before `start`. A Codex target reads `~/.codex/skills/gstack-cso/SKILL.md` and a Claude target `cso`; both call the same installed launcher. The brief authorizes up to three nested challenge reviewers on the same route (`/cso`'s own cap) and tells the delegate to return findings in its result and post them nowhere.

The Claude-native adapter needs nothing new. The step's own wording ("clean checkout of exactly the head SHA") is what a Claude subagent follows in the integration worktree.

### Self-accepted grilling answers

The design tree was walked with `grill-with-docs`, and each answer was accepted by the planner. None creates a new seam, deletes an owner-facing command or flag, or contradicts ADR-0001 or the CLAUDE.md own-rules rule.

1. **Granularity: per PR head, not per ticket candidate.** The merge gate is per PR. A static run is capped at 600 seconds, and running it per ticket multiplies that by the ticket count. ADR-0001's per-ticket review is code review, which this doesn't change.
2. **Trigger: Heavy weight, or the actual diff.** No path regex. Heavy is recorded, so it forces the check deterministically. The diff judgment catches a mis-weighted ticket (email and secrets aren't in Heavy's definition). That is the same "recorded weight and actual diff" rule T3 already uses for the review route. A path regex differs per repo, and it both misses changes and fires on ones that don't matter.
3. **Base: the merge-base SHA, passed explicitly.** Verified in `snapshot.ts`: the comparison is two-dot against the base tree and defaults to `origin/main`.
4. **Checkout: clean, at exactly the head SHA.** Verified: the snapshot includes nonignored untracked and uncommitted files. ADR-0001 already says reviewers who execute use "a checkout isolated at that revision".
5. **Static only.** `--comprehensive` needs Docker runtime profiles, takes up to 30 minutes, and produces repair candidates the step wouldn't use.
6. **Clean is `/cso`'s own wording.** It is "complete" plus "No supported findings in the assessed scope", with no severity threshold of autopilot's own. The existing text sends every finding to the user, so an informational finding parks too. Hypotheses don't block, because `/cso` lists them separately as unconfirmed.
7. **Findings park the PR; the arbiter is not called.** This resolves the contradiction between "never fixed automatically" and the arbiter's **continue** in favour of the owner's explicit rule. The fix still happens, after one 👍.
8. **The entry is redacted.** It carries ID, severity, location and the local inspect command, never the scenario or excerpts. That follows `/cso`'s own rule against sending findings to shared ledgers. Redacted reports stay in gstack's private state for 30 days.
9. **A run that isn't clean parks the PR with its prerequisite named.** The arbiter can't install a launcher or raise a hard 600-second cap.
10. **No setup check for the launcher.** `/cso` already fails loudly with **not assessed** when it is missing, and item 9 turns that into a parked PR with the reason. A setup check would duplicate it.
11. **Route: the selected review route.** This is flagged for the owner below, because it changes which model audits Heavy PRs.

### Decision list

No item needs the owner before work starts. Each item below was approved by the planner and is recorded so the owner can overturn it.

**D1 · flagged (owner config, not blocking)** · waits: nothing
The security check runs on the selected review route: heavy-review (Opus on this machine) for a PR with Heavy work, independent code review (Sonnet) otherwise. Today Claude-native runs it on Opus and T3 on Sonnet.
➡️ Yes. Heavy PRs are where the check matters most, and Opus there keeps your 2026-11-07 choice. To pin one model: `/autopilot routes set cso to <model> globally`.

**D2 · flagged (behaviour) · waits: nothing**
Security findings park the PR every time, including under unattended runs, and the arbiter never sends a fixer for them on its own.
➡️ Yes. This is what "never fixed automatically" already says, and one 👍 per entry is a small cost for an auth or payments fix.

### Dependencies on other candidates

- **Depends on candidate 1 (`role-policy`):**
  - It deletes the Models table, including the stale "`/cso` (run it in an Opus subagent)" row (:341) and `/cso` in `--judge` (:349). This spec doesn't edit them.
  - Its role list should read "`/cso` uses the selected review route" instead of "inherits independent code review". Its build-step-10 repoint should name that route.
  - `--judge` should set both selected review routes (independent and heavy-review), so `--judge sonnet` still moves the security check, as it does today.
- **Depends on candidate 2 (`ask-module`):** the park entry uses its decision-list format (kind `human`, `waits: PR #n`). The redaction rule is a constraint on the entry's body, not a new format. If candidate 2 lands first, cite its format. If not, the step's wording stands alone.
- **Depends on candidate 6 (`named-steps`):**
  - "steps from Design review onward" is a name-based citation. Use candidate 6's step names if it lands first.
  - Its D1 deletes the Effort table, whose Lite row skips the Security step. If D1 is rejected, the rewritten Lite row must keep the Security step when it triggers.
  - Its `## Ticket weight` section should list "forces build's Security step" among Heavy's effects as a pointer, not a restatement.
- **Touches candidate 3 (`hard-stops`):** its judgment stops (migrations, customer email, production config, secrets handling) are held at the merge gate, and the security check also triggers on email and secrets. The two are independent gate lines: one is a judgment the user makes, the other is an audit result. Neither replaces the other. `gstack-cso` matches no run-guard pattern, verified against today's `run-guard.sh`.
- **Unrelated:** the CLAUDE.md global rule that cleanup and kill scripts get `/cso` and `/adhd` reviews is a rule about this machine's tooling, not about autopilot's Security step. Nothing here touches it.

## Testing Decisions

- **What a good test is here:** the behaviour is prose an agent follows, so tests check the installed pack contract the prose depends on, not phrases (candidate 6's style). Prior art is `test_gstack_and_pocock_skills_installed` and the pstack skip pattern in `tests/test_skills.py`.
- **New tests:**
  - `/cso` launcher contract. `~/.claude/skills/gstack/bin/gstack-cso-launcher` exists and is executable, and `--help` lists `start`, `--diff` and `--base`. `--help` is read-only and returns in about a second.
  - Codex `gstack-cso`. When `~/.codex/skills` exists, `gstack-cso/SKILL.md` exists, and the launcher path it names is executable. The test skips otherwise.
  - Each test is shown red once: point it at a missing path through a scratchpad copy of the test, not by editing the install.
- **End-to-end proof** (attached to each PR, not committed): a throwaway fixture repo in the session scratchpad with three commits on a branch.
  - **Base.**
  - **A benign change.** Expect **complete** and no supported findings.
  - **A route that skips an auth check.** Expect a supported finding.

  Also advance a fake `main` past the base, to show that passing the merge-base keeps main's change out of the changed paths (`gstack-cso inspect` lists them). Delete the fixture with `cc-clean` afterwards.
- **Gate:** `python3 -m pytest -q` stays green (76 passed at e38126d).

## Out of Scope

- The Models table rows and the `--judge` definition (candidate 1); the decision-list format (candidate 2); hard-stop categories (candidate 3); the Effort table and step names (candidate 6).
- `--comprehensive`, Docker runtime profiles, `/cso --recheck`-based closure, and `--offline`.
- Any script to run or parse `/cso`. The helper already persists and validates its reports.
- Per-ticket security checks.
- Changing what the user decides: findings still wait for them.
- The global CLAUDE.md `/cso` review rule for cleanup scripts.

## Further Notes

### plan-eng-review applied (unattended, recommended answers taken)

- **Scope:** three files plus one test file. The files are SKILL.md (one paragraph replaced, two lines edited), T3.md (one cell, one phrase, one sentence) and `tests/test_skills.py` (two tests). There is no new script. SKILL.md grows by about 6 lines. The minimum was considered and rejected: fixing only the T3 stage table leaves the base, clean and park gaps, which hit Claude runs too.
- **Architecture:** each realistic failure, and what handles it:

  | Failure | Handled by |
  |---|---|
  | `origin/main` is stale or wrong | the explicit merge-base |
  | the checkout is dirty | the clean-checkout check before `start` |
  | the head moves after the check | the recorded SHA must match the head at the merge gate (`--match-head-commit` already pins the merge) |
  | the launcher is missing or the budget runs out | not clean, so the PR parks with the prerequisite named |
  | a Codex child looks for `cso` | the T3 brief names `gstack-cso` |
  | a public-repo disclosure | the redacted entry |
  | three concurrent units each running `/cso` | unverified (below); a lock failure surfaces as **not assessed**, never as clean |

- **Code quality:** the change removes a contradiction (arbiter versus "never fixed automatically"), one undefined term ("clean") and one cross-harness model mismatch.
- **Tests:** see above. The fixture run covers both gate outcomes and the base bug.
- **Performance:** at most one static run per PR head, 600 s cap. Heavy PRs now always pay it.

### Not verified

- **Whether a T3-launched Codex child runs with `~/.codex/config.toml`'s `sandbox_mode = "danger-full-access"`.** `/cso` writes private state under gstack's state root, outside the repo. A sandboxed child would fail **not assessed**, never pass. Ticket 02's live run proves it.
- **Whether concurrent `gstack-cso start` calls on one machine serialize.** The launcher has an "installation lock". Not tested; it surfaces as **not assessed** if they don't.
- `/cso`'s full behaviour (findings, challenge, report) was read from its SKILL.md and source, not exercised. Only `--help` and `schema`, both read-only, were run.

## Glossary and ADR proposals

- **Security check** (new): the conditional security audit of a PR's head, run when the PR holds Heavy work or touches auth, payments, email or secrets. Clean means the audit covered its scope and supports no finding. Its findings wait for the user. _Avoid:_ cso review, security review (the route editor's label for its route).
- **ADR:** none. Every choice here is reversible by editing one paragraph, and it fits ADR-0001 ("reviewers inspect the committed diff between the recorded base and candidate … a checkout isolated at that revision").

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Build record

| Ticket | Role | Route | Base | Dispatch | Candidate | Result |
|---|---|---|---|---|---|---|
| 01 | TDD worker | claude sonnet | 1b01617 | native Agent | 4ecb5b4 | 3 red as intended; launcher test shown red via copy |
| 01 | builder | codex gpt-6.2-sol medium | 4ecb5b4 | cso-t3-01-build-r1 (T3) | 5aebbce | merged, 191; SKILL.md 363→369; e2e proof in ticket |
| 02 | TDD worker | claude sonnet | 11a5673 | native Agent | 3993a61 | 2 red as intended; Codex launcher test shown red via copy |
| 02 | builder | codex gpt-6.2-sol medium | 3993a61 | cso-t3-02-build-r1 (T3) | 41f01b9 | merged 5006eb4, 196 |
| 02 proof | security check | codex gpt-6.2-astra high | fixture 0f74d25 | cso-t3-02-live-proof-astra (T3) | f61bd31 | complete, 1 supported finding (high) |
| review fix r1–r5 | orchestrator | session | 41f01b9 | direct | f0137fc | five fixer rounds; recheck r5 CLEAN |
| base merge | orchestrator | session | f0137fc + t3 df38b3b | direct | b5a0ac0 | ask-module conflicts resolved; security parks without the arbiter; 222 |
| base-merge check | independent code review | claude claude-sonnet-5-5 | f0137fc | pr12-basemerge-b5a0ac0 (T3) | b5a0ac0 | CLEAN; PR #12 merged as 21ef485 |

## Comments

- 2026-12-03, triage:

> *This was generated by AI during triage.*

Resolved: shipped in PR #12 into `autopilot/t3-routing-followups`; every ticket is resolved or wontfix. The stale `ready-for-agent` line was corrected at the owner's approval.
