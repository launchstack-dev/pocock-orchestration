# Portable Autopilot delegation in T3

Status: ready-for-agent
Blocked by: stages 1 and 2, none: run control merged in PR #25, and on 2026-12-05 the owner moved them ahead of the first product run so that run can use Geekom ("Yes do it"). They touch Roles and `T3.md`, not Ask, and build while no run is live. Stage 2's Geekom pilot also waits on the owner signing Codex in there; the launching thread then trusts the run guard hook there (owner's yes, 2026-12-05). Stage 3 waits on the stage 2 pilot report and the owner's explicit yes: it changes where the run guard holds.

## Problem Statement

I want one Autopilot orchestrator session on my Mac to delegate work to Codex on either the Mac or Geekom. Today some assignments depend on scratch files or installed skills that happen to be visible to the orchestrator. The lead also needs consistent evidence that a delegate ran in the intended place, used the right revision, and completed the required checks before it advances the run.

## Solution

Give each worker a portable brief and require a versioned result the orchestrator can validate. Use the same handoff on both machines. Prove it first with an attended Mac Codex assignment, then add explicit Geekom placement and candidate transfer. Enable unattended remote writes only after proving the existing run guard works through the remote T3 session.

## User Stories

1. As an owner, I want one orchestrator session on the Mac, so that one lead owns the run, decisions, and merge gate.
2. As an owner, I want to route a role explicitly to Mac or Geekom Codex, so that I can choose where it runs.
3. As an owner, I want existing role routes to work without placement overrides, so that I can adopt remote placement incrementally.
4. As an owner, I want to see the effective environment, project, and provider, so that I can verify placement.
5. As a builder, I want the objective, base, allowed edits, and checks in the brief, so that I can start without the lead’s scratch files.
6. As a delegate, I want required tools and skills named, so that I can report missing dependencies precisely.
7. As a TDD worker, I want to share the builder’s checkout and show the expected red test, so that the builder can make it green in the same checkout.
8. As a fixer, I want the finding and authorized scope, so that I can address it without treating a reviewer’s proposed remedy as permission.
9. As a reviewer, I want the exact base and candidate, so that my verdict applies to the revision the lead will integrate.
10. As an arbiter, I want the evidence and decision criteria in the brief, so that I can return a ruling from the relevant facts.
11. As an orchestrator, I want explicit evidence and blockers in each result, so that missing evidence cannot advance the run.
12. As an orchestrator, I want to fetch an exact remote candidate SHA, so that the Mac reviewer can inspect the commit produced on Geekom.
13. As a replacement orchestrator, I want to recover an uncertain dispatch from its saved target and request ID, so that I avoid starting a second writer.
14. As an owner, I want the run guard active on every participating checkout that writes unattended, so that the same hard stops apply remotely.
15. As an owner stopping a run, I want pending remote cleanup visible, so that a disconnect cannot make cleanup appear finished.

## Implementation Decisions

- Put the seam at dispatch of one assignment. Role policy supplies the objective, revision, scope, checks, and evidence needed. The existing T3 adapter resolves placement and manages the assignment lifecycle. The orchestrator consumes the validated result and owns the next transition.
- Start with one versioned, human-readable brief and a small deterministic result validator. Include required instructions inline or reference portable repository content at a known revision. A role that invokes a full skill or helper declares that dependency and resolves it on the worker.
- Require the result format to distinguish completion, blocked work, and failure. Carry observed revision and check evidence as required by role. Keep review verdicts and arbiter rulings distinct from execution status. Bind the result to the recorded assignment and revision, and verify Git evidence before integration. Missing or inconsistent evidence leaves the transition pending. Expected TDD red is valid evidence for the TDD role.
- Preserve ADR-0001’s shared builder/TDD checkout, independent review, retry and fallback policy, and single orchestrator. A route override that cannot honor required checkout sharing is unavailable for that assignment.
- Extend existing role route precedence with optional T3 environment and project. Validate the effective target and its capabilities in the selected environment. Use the existing T3 parameters and tracker checkpoint for placement, request ID, task, thread, and worktree evidence. Preserve authorized fallback order. Reconcile an uncertain dispatch before assigning another writer.
- For remote worktrees, preflight a reachable target and a base that the remote project can resolve. Verify the actual checkout revision before editing. Establish an authorized Git ref for candidate transfer and verify the fetched SHA on the Mac. Keep acceptance with the lead.
- Stage delivery as handoff and attended Mac pilot, then explicit placement and attended Geekom pilot, then unattended remote integration. Reuse the existing run guard with the same run ID in each participating Git common directory. Verify hook enforcement through T3 before unattended writes. Confirm writers have stopped before clearing markers and keep disconnected cleanup pending until verified.

## Testing Decisions

- Test observable behavior at the assignment handoff and the existing T3 adapter seam. Use representative builder, TDD worker, fixer, reviewer, and arbiter results. Cover malformed or missing evidence, wrong revisions, expected red, and a completed review with findings. Follow the existing Python test suite’s executable-check style.
- In an attended Mac Codex pilot, run a bounded assignment and independent review. Verify the brief works without scratch-file access and a lost dispatch reply is reconciled before replacement.
- In an attended Geekom pilot, prove environment, provider, project, worktree base, and return of the exact candidate SHA to the Mac. Exercise disconnect and recovery while an assignment may still be live.
- Extend the existing run-guard coverage with a disposable remote T3 Codex test. Verify the hook itself blocks the prohibited operation, that a disconnect preserves the active guard, and that explicit stop clears it after reconnect.

## Out of Scope

Automatic load balancing, per-machine capacity scheduling, library-wide skill sync, Caveman, ACP changes, and moving the orchestrator to Geekom.

## Further Notes

Builds on [the existing environment-routing issue](issues/01-delegates-on-other-machines.md). A targeted read-only Geekom probe succeeded and three untargeted delegates ran on the Mac. Use those observations to scope this spec to explicit placement. An attended remote Codex build and candidate transfer remain to be proven. The Geekom probe reported Codex signed out at the time it ran. Resolve any required login and tools before the remote pilot.

## Comments

- 2026-12-05, launching thread of the decision-sizing run, reviewed with the Codex `/adhd` review of the same day (thread "ADHD Spec Review"):
  - **Fits the pivot.** It adds no rule to Ask. Story 10 (the arbiter's criteria in the brief) is met by the check rule in `.scratch/decision-criteria/spec.md`; cite it rather than restate it.
  - **One review status.** The result format reuses the review status line from `.scratch/decision-criteria/spec.md` (`Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED`) for reviewer roles.
  - **The guard on this Mac comes first.** Codex already runs here without the hook: review-debt 35 showed that a registered hook is not called until it is trusted. Stage 1's Mac pilot is attended, so it may run before that is fixed; no unattended Codex writer, local or remote, runs until the block check passes in the harness and checkout it will use.
  - **Adopt the `/adhd` review's three amendments** as acceptance criteria: a fresh lead recovers a lost dispatch from the checkpoint alone, or parks it with retries and fallback held, including a writer that finished during the outage; every exit, the bound included, accounts for queued and unconfirmed writers and keeps the marker on (the local half is now in `.scratch/decision-criteria/spec.md`); the Geekom pilot starts from a base that exists only on the Mac and disconnects between publishing the candidate and the Mac fetching it. Also its two false passes: hook registration without invocation, and a TDD red test lost in the checkout handoff.
  - **Slice by stage.** Three stages, fifteen stories: cut one set of tickets per stage, and file stage 3 only after stage 2's pilot report.
  - **Owner actions before stage 2:** sign Codex in on Geekom (the probe found it signed out) and trust the run-guard hook there; trust it on this Mac too. Geekom is linked in T3 as `agents` and reachable (checked 2026-12-05).
