# Autopilot

Autopilot coordinates planning, implementation, review, and retrospectives across a run.

## Language

**Orchestrator session**  
The run's lead. It coordinates work across tickets and owns delegation and escalation decisions inside the run. Under T3 the owner talks to the owner's thread, not to it.

**Owner's thread**  
The thread the owner launched a run from. It watches the run, relays the owner's answers, and when the run stops checks its claims and reports the closing list. It never dispatches into a live run, and it hands long planning and building to their own sessions. In Claude Code without T3, one session is both.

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
A fresh agent that receives a question, options with one recommended, and evidence. It works without the asker's reasoning and returns one option, a one-line reason, and high or low confidence. On a disputed finding, test or objection, high confidence means its check settled the question as worded; other rulings report confidence as before. Its callers are the panel, the debate, `--auto-grill`, grilling's close, build's failed checks, disputed review findings and disputed acceptance checks. _Avoid_ “panel judge” and “fix judge.”

**Review status**  
The first line of a ticket review or a PR review: `Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`. The merge gate reads a ticket review's line for its candidate and the PR review's for the head being merged. The security review has its own line of the same shape.

**Blocking finding**  
A review finding that cites a file and line and the acceptance criterion, spec decision or documented standard it breaks. One or more makes the status FINDINGS.  
_Avoid_: "must fix" without a citation.

**Nit**  
Any other review finding. It is recorded and never blocks a merge.

**Ask**  
The one rule for putting a question to whoever answers it. Attended, that is the user via AskUserQuestion. Unattended, the decision's size and the charter's Autonomy tier answer it, size first (except under `--auto-grill` outside `plan --auto`, where the size is recorded but does not change who answers); with no charter, the size alone answers it. Every ask carries a recommended answer.

**Attended / Unattended**  
Whether a user started this command and is answering. Unattended is `/autopilot run`, `plan --auto`, `--auto-grill`, `/autopilot build` once its Setup check, Verify-skill check and Ticket-graph check pass, or a brief that says so.

**Autonomy tier**  
`agent`, `panel`, `returned`, `debate` or `human`, the charter line that answers an unattended ask. A charter line pins its topic's tier; a decision's size selects a tier too, and the stricter of the two answers, except under `--auto-grill` outside `plan --auto` (see Ask).

**Decision size**  
What a wrong answer to an unattended ask costs: Gated, Large, Medium or Small, each with a test the repo and tickets can check. The size selects the tier, and a charter line can only make that tier stricter, except under `--auto-grill` outside `plan --auto` (see Ask). It is sized again, upward only, as tickets come to depend on it.

**Sizer**  
A fresh delegate on the arbiter's route with its own brief: a second role on that route, not a change to the arbiter's interface. It never receives the asker's reasoning or a suggested size, and returns one size with the test clause that fired and the file, ticket or decision that satisfies it.

**Gate**  
A named kind of decision no agent settles on its own (except under `--auto-grill` outside `plan --auto`, see Ask): money movement, live data, a deploy, secrets, auth, a public contract used outside the repo, a data model already used outside the repo. A decision that matches a gate is Gated. With no charter, these are the default gate list.

**Debate**  
The tier a Large decision selects. A round is two fresh cynics (red teams on the heavy-review route, each briefed as a cynic) plus the arbiter. Consensus is a round in which no objection is upheld, and the decision is then accepted. An upheld objection starts the next round, at most three rounds in all, and after the last the question follows the `human` tier with the surviving objection quoted.

**Decision list**  
The open decision entries on the parent issue, one comment each, in Ask's format. Replies settle them.

**Planning session**  
The session responsible for one plan, including its design decisions, spec, and ticket breakdown.

**Implementation session**  
The session responsible for one ticket's production code, behavioral tests, and combined candidate for independent review.

**Verify skill**  
The repository's pstack-built `verify-<app>` skill and its feature map, owned by `/autopilot verify` and read only by Prove. Use “verify skill” for the artifact sometimes called a “proof map” or “verify map.”

**Stale**  
The state of a verify skill when the last commit touching it is 3 or more days old or 10 or more commits behind the base HEAD, or the skill was never committed.

**Acceptance list**  
The charter's Success measures written as checks in `docs/agents/acceptance.json`: the run's definition of done.  
_Avoid_: tests.json, done list.

**Acceptance check**  
One entry of the acceptance list: a command that exits 0 when its measure holds, or `owner` when only the user can confirm it.  
_Avoid_: acceptance test (it may not be a test).

**Verdict**  
The last line of `bin/acceptance`'s output: DONE, NOT DONE or ERROR.

**Launch**  
Starting an unattended run through Preflight, Brief and one confirmation, then starting the run lead with the completion condition (the `/goal` line, which the user types on Claude Code and launch sends to the run thread under T3 once it reads back as full-access).  
_Avoid_: kickoff, front door.

**Completion condition**  
The one text that says when a run is done, including the acceptance verdict (with no charter, every named spec merged), tracker output, status table and closing list, or the turn bound. The run lead receives it as a `/goal` line.  
_Avoid_: launcher (the whole `/goal` line), goal prompt.

**Run id**  
The name launch gives a run, made from the repo folder plus the launch time to the minute, so two runs launched on one day get different ids. The guard and a resume use the same id.  
_Avoid_: prompt slug.

**Run notes**  
Instructions for one run only, posted as one comment on the run's parent issue. Lasting instructions go in the charter.
