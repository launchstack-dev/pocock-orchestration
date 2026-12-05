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
- Require the result format to distinguish completion, blocked work, and failure. Bind results and role-specific check evidence to the recorded assignment and revision. Missing or inconsistent evidence leaves the transition pending. Keep review verdicts and arbiter rulings distinct from execution status. Use the [run-control spec](../decision-criteria/spec.md) for review status and the arbiter's check rule.
- Preserve ADR-0001’s shared builder/TDD checkout, independent review, retry and fallback policy, and single orchestrator. An override that cannot honor checkout sharing is unavailable for that assignment. The TDD worker records the test and its expected failure. The builder reproduces that failure in the shared checkout before editing production code.
- Extend existing role route precedence with optional T3 environment and project. Validate the effective target and its capabilities in the selected environment. Before dispatch, checkpoint the effective target and stable request ID. Add task, thread, and worktree evidence when T3 returns it. A replacement lead uses the saved checkpoint to recover the original assignment, including its result if it finished during the outage. If the lead cannot establish the writer's state, park the assignment and hold retries and fallback for that work.
- Before dispatching a remote writer, make the exact base reachable from the selected project and have the worker verify its checkout revision before editing. Retain the authorized candidate ref until the Mac lead verifies the fetched SHA and can open the corresponding check evidence independently of the worker session. Verify Git evidence before integration. Acceptance stays with the lead.
- Before queueing any unattended writer, including a fallback, require a successful T3 hook block check for the selected configuration and the same run ID in the actual checkout's Git common directory. Repeat the block check when that configuration changes. Apply the [run-control stop rule](../decision-criteria/spec.md) to every participating checkout at every exit, including the turn bound. Keep that run's marker on and report cleanup pending while any queued, running, or unconfirmed writer can still start or resume.

## Testing Decisions

- Test observable behavior at the assignment handoff and the existing T3 adapter seam. Use representative builder, TDD worker, fixer, reviewer, and arbiter results. Cover malformed or missing evidence, wrong revisions, expected red, and a completed review with findings. Follow the existing Python test suite’s executable-check style.
- **Stage 1 — Portable handoff and attended Mac Codex pilot.** Run a bounded assignment and independent review without access to the lead's scratch files. Drop the reply after T3 accepts the writer and before the lead records the task ID. Give a replacement lead only the checkpoint. Verify it recovers the original assignment or parks it with retries and fallback held. Include a writer that finishes during the outage and verify recovery returns its existing result. For TDD, exercise the shared checkout handoff with an uncommitted red test and verify the builder reproduces the expected failure.
- **Stage 2 — Explicit placement and attended Geekom pilot.** Start with an integration commit available only on the Mac. Verify the effective environment, provider, project, and exact base on Geekom. Disconnect after the worker publishes the candidate and before the Mac fetches it. After the worker session closes, verify the lead fetches the same SHA and opens the check evidence without dispatching another writer. Repeat lost-dispatch recovery while a Geekom assignment may still be live.
- **Stage 3 — Unattended remote integration.** File this stage's tickets after the Stage 2 pilot report. In a disposable remote T3 Codex checkout, observe the hook blocking a prohibited operation. At the turn bound, disconnect with a writer queued and verify the report shows pending cleanup and the marker stays active. After reconnect, confirm no writer can start or resume, then verify cleanup clears only this run's marker. Cover explicit stop as well.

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
