# 01: The orchestrator stays on this machine; delegates run on other machines through T3

Status: needs-triage
Category: enhancement
Blocked by: None
Source: owner request, 2026-12-03 (after confirming that autopilot never uses T3 environments).

## What happens now (verified 2026-12-03)

Every session a run creates runs on the machine of the thread that dispatched it:

- Launch's T3 adapter calls `t3_thread_launch` without an `environmentId`.
- T3.md's dispatch calls `delegate_task` with a provider, model and options, but never `target.environmentId`.
- `~/.config/autopilot/routes.md` has no environment field. T3.md mentions "the selected environment" only for capability discovery at setup and route editing.
- No environments are linked today: `t3_environment_links` returns none.

So the lead, builders, TDD workers, reviewers, fixers, the arbiter and acceptance runs all share this Mac. Disk on this Mac is the constraint, and run's "at most 3 units at once" exists only because of it.

## What the owner wants

- The **orchestrator** (the run lead) always runs on this machine.
- **Delegates** run on other machines. The orchestrator uses T3's load balancing to choose the machine when it starts each session, so work spreads across the linked machines.
- **An environment per role** is acceptable as an explicit override in the routes (for example, builder and fixer on the VPS). The default is to let T3 balance.
- The concurrency cap becomes per machine, not one cap for the whole run.

## Questions the design must answer

1. **What T3 offers.** The agent-facing tools show `delegate_task`'s `target.environmentId`, `t3_thread_launch`'s `environmentId`, and `t3_environment_links`, which says whether each machine answers. No balancing tool is visible. Find out whether T3 balances on its own (for example, when `environmentId` is omitted, or through a preference), or whether autopilot must pick a machine itself from `t3_environment_links`. This is the first spike.
2. **Code reaches the other machine only through the remote.** Unpublished local commits are invisible there. Base commits, integration branches and candidate SHAs must be pushed before a remote delegate starts or a reviewer checks out. Each environment needs the repo as a T3 project (`target.projectId`).
3. **The run guard must hold remotely.** The PreToolUse hook and the run's marker exist only on this Mac, so a remote delegate's hard stops (push to main, force push, deploy, secrets) would go unenforced. A remote machine needs the hook registered and the run armed for the same run id, or remote dispatch stays off. This is a blast-radius item: it needs a spec, a review and an explicit yes.
4. **Skills and config parity.** The remote machine needs autopilot (on the same branch as here), gstack, the Pocock skills, pstack, `routes.md`, `gh` auth and provider auth. Launch's Preflight would check this for each environment it plans to use.
5. **Capabilities per environment.** `orchestrator_capabilities` resolves per environment. A route's model may be available here and not there.
6. **Where acceptance runs.** `bin/acceptance` checkouts live under the main checkout's `.claude/worktrees/`. Decide whether acceptance stays with the orchestrator or moves to a delegate.
7. **Cleanup and resume on the other machine.** ADR-0001's cleanup and reconciliation (worktree removal, `cc-done`, settling threads) must work for remote checkouts. A resumed orchestrator must find remote delegates.

## Related

- Architecture-review-2026-12-03 issue 03 (dispatch: the lead runs build, and each unit is one role dispatch). The environment becomes part of each dispatch.
- Architecture-review-2026-12-03 issue 01 (run state): each unit's record gains its environment.
- `docs/adr/0001-delegate-planning-and-implementation.md` (cleanup and resume) and `skills/autopilot/T3.md` (dispatch, route editor).

## Recommendation for triage

➡️ Route it to the architecture plan (arch 01–05), preceded by one spike:
1. link one machine;
2. dispatch one `delegate_task` there with `target.environmentId`;
3. record what T3 balances by itself, and whether the guard hook fires there.

Dispatch and run state are being redesigned in that plan anyway.

## Comments
