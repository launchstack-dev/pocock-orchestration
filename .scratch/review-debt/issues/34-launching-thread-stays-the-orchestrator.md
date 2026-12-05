# 34: the launching thread stays the orchestrator and takes the run back up

Status: folded into `.scratch/decision-criteria/spec.md` (**The owner's thread**) on 2026-12-04, with the three triage questions answered there: the wait is a scheduled check, not a tool call that blocks; other work during the wait is fine; it is a new step after launch's **Start**.
Category: enhancement
Blocked by: None
Source: the owner, 2026-12-04, after launching run `pocock-orchestration-2026-12-04-1733`: "this should always happen. the launch keeps going to a new session and abandoning the original. means we're not clear about who the real 'god' orchestrator is."

## Problem

Under T3, launch's **Start** creates a new top-level thread for the run, gives the owner its link and ends. Nothing tells the launching thread when the run stops, and nothing says who acts on the run's result. In three launches so far the owner had to come back and ask for the status. The thread that holds the context (the spec, the decisions, what comes next) drops out at the moment the work starts.

Two threads can each look like the one in charge: the launching thread, which the owner talks to, and the run's lead, which dispatches every delegate. The skill names the lead the **orchestrator** in `## Roles` and says nothing about the launching thread after **Start**.

## Proposed rule

- The launching thread is the owner's one point of contact. After **Start** it waits on the run thread (T3's thread wait, repeated until the run and its delegates settle) and does not end its part of the launch at the link.
- When the run stops, the launching thread reads the run's final status from the tracker parent and the thread, checks the claims it will repeat against evidence (merged PRs, the guard reading `run: none`, the base's suite result), and reports the closing list to the owner.
- It then takes the next step that needs no owner answer (the next spec's launch brief, triage of what the run filed) and brings the owner only the decisions.
- The run's lead keeps its role: it dispatches and merges inside the run. The launching thread never dispatches into a live run and never works a unit itself.
- Name the two roles so the question has one answer. Suggested: the launching thread is the **owner's thread**, the run's lead stays the **orchestrator** of that run.
- Claude Code without T3 has no second thread to wait on; there the owner types the `/goal` line in a session that is both. Say so.

## To settle at triage

- Whether waiting inside a tool call is acceptable here. Review-debt 33 records that the same idea was declined for the lead waiting on its delegates; this is a different thread waiting on a whole run, and the wait tool returns on a timeout and is called again.
- What the launching thread does when the owner sends it other work during the wait.
- Whether this belongs in launch's **Start** or in a new named step after it, and which callers of **Start** change (run's resume path relaunches through it).

## Comments
