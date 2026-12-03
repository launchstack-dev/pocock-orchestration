# Autopilot

Autopilot coordinates planning, implementation, review, and retrospectives across a run.

## Language

**Orchestrator session**  
The session accountable to the user for an entire Autopilot run. It coordinates work across tickets and owns delegation and escalation decisions.

**Role**  
A kind of delegated work in a run (planner, builder, fixer, reviewer, arbiter, …) that a role route is chosen for.

**Role route**  
The user's configured choice of harness and model for a delegated role, together with any authorized alternatives if that choice is unavailable.

**Attempt**  
One completed try at a ticket, a PR fix or a run unit. Failed attempts drive escalation. An expected red test does not count.

**Escalation route**  
The stronger route a role's third attempt runs on.

**Availability fallback**  
The next authorized route when the chosen one can't run (quota, limit, missing harness). It does not count as an attempt.

**Arbiter**  
The role that resolves disputed judgments, including disagreements between a builder and a reviewer.

**Planning session**  
The session responsible for one plan, including its design decisions, spec, and ticket breakdown.

**Implementation session**  
The session responsible for one ticket's production code, behavioral tests, and combined candidate for independent review.

**Verify skill**  
The repository's pstack-built `verify-<app>` skill and its feature map, owned by `/autopilot verify` and read only by Prove. Use “verify skill” for the artifact sometimes called a “proof map” or “verify map.”

**Stale**  
The state of a verify skill when the last commit touching it is 3 or more days old or 10 or more commits behind the base HEAD, or the skill was never committed.
