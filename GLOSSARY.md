# Autopilot

Autopilot coordinates planning, implementation, review, and retrospectives across a run.

## Language

**Orchestrator session**  
The session accountable to the user for an entire Autopilot run. It coordinates work across tickets and owns delegation and escalation decisions.

**Role route**  
The user's configured choice of harness and model for a delegated role, together with any authorized alternatives if that choice is unavailable.

**Arbiter**  
The role that resolves disputed judgments, including disagreements between a builder and a reviewer.

**Planning session**  
The session responsible for one plan, including its design decisions, spec, and ticket breakdown.

**Implementation session**  
The session responsible for one ticket's production code, behavioral tests, and combined candidate for independent review.
