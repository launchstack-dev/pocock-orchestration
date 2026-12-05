# Spec: run control (a checkable review, a checkable ruling, the turn bound, and who takes a run back up)

**Status:** resolved via PR #25
**Category:** enhancement
**Blocked by:** None. `.scratch/decision-sizing/spec.md` is merged (PR #23 and PR #24), and this spec is written against that text.
**Source:** the architecture review of 2026-12-04 and its grilling with the owner; then the owner's review of the merged skill against the two research runs in `docs/research/autonomous-*` on the same day, which cut this spec down ("ok go" to five recommendations). The first version of this spec is in git history at `650cfce`.

## Why this spec got smaller

The owner and the launching thread reviewed the merged skill against the research on 2026-12-04. The backbone holds: a charter written up front, acceptance checks the author did not write, fresh reviewers, the merge gate, the run guard. Three things did not hold:

- The decision-sizing spec was written at rule level, and its build sent 19 decisions to the owner. The research says a spec written in fine detail passes its errors on to the build.
- The debate and the arbiter's confidence rest on thin evidence, and nothing has measured them on a product build.
- The skill doubled in three days, and Ask more than tripled in one.

So: **Ask is frozen** (see `CLAUDE.md`) until a product run reports its decision counts. This spec keeps only what the evidence or the last run supports, and each piece is a few sentences, not a table.

## Problem Statement

- Every merge depends on a review being "clean". The word has no definition and no status line, and nothing ties a review to the head being merged. The security review has all three.
- When a builder disputes a finding, or an arbiter rules on an objection, nothing says what the ruling rests on. The `escalate` rule reads the arbiter's confidence, which the research finds miscalibrated.
- At the turn bound the lead can only stop. The last run was two tickets from done at its bound, and the owner extended it by hand.
- Under T3, launch starts the run in a new thread and ends. In three launches the owner had to come back and ask what happened. Nothing says which thread is the owner's point of contact.
- An unattended plan has no limit on how many questions it can send the owner. A plan that needs many is a plan that was specified in too much detail.
- Nothing looks at a run's decisions afterwards. A ruling the owner reverses teaches the next run nothing.

## Solution

Six small rules, each in the step that already owns the subject. None adds a tier, a role or a table to Ask.

## What changes for the owner

| Today | After |
|---|---|
| A review says clean in its own words | It opens with a status line naming the head and base; the merge gate reads that line |
| A disputed finding is ruled on by judgment | The ruling cites a check someone else ran; with no check possible the finding is upheld |
| The arbiter's confidence is whatever it reports | High only when its check settles the question as worded |
| The lead stops at the bound, whatever the run's state | A run that is making progress gets one extension from the lead; a second is the owner's |
| The launching thread ends at the link | It stays the owner's thread: it watches the run, checks its claims and reports the closing list |
| A plan can raise any number of owner questions | The sixth open owner question stops the plan with a recommendation to re-scope |
| Nothing reviews decisions | The run-end retrospective lists the rulings that were later revised, with counts |

## User Stories

1. As the owner, I want each review to open with a status line naming the head and base it read, so that the merge gate can check the review belongs to the head being merged.
2. As the owner, I want a blocking finding to cite a file and line and what it breaks, so that a fixer and an arbiter can check it, and nits never stall a merge.
3. As the owner, I want a review that could not read the diff to say so, so that silence is never read as clean.
4. As the owner, I want a ruling on a dispute to cite a check that someone other than the claimant ran, so that I can re-run it.
5. As the owner, I want a finding that nobody can check to be upheld, so that doubt costs a fixer round and not a bad merge.
6. As the owner, I want the arbiter's confidence to mean its check settled the question, so that the `escalate` rule rests on something I can verify.
7. As the owner, I want a run that is making progress to extend itself once at the bound, so that it doesn't stop two tickets from done.
8. As the owner, I want a run that is not making progress to stop at the bound, and any second extension to be mine.
9. As the owner, I want every writer still running or unconfirmed at any stop to keep the guard until it is confirmed stopped, so that no agent writes unguarded after the run ends.
10. As the owner, I want the thread I launched from to tell me when the run stops and what it left for me, so that I never have to go and ask.
10a. As the owner, I want my thread to hand long planning and building to their own sessions and keep only short results, so that a long dialogue never fills the context I steer from.
11. As the owner, I want one answer to "which thread is in charge": the run's lead inside the run, my thread for everything I see.
12. As the owner, I want a plan that needs more than five answers from me to stop and say the spec is too detailed, so that I re-scope once and don't answer nineteen questions.
13. As the owner, I want the run-end retrospective to list the rulings that were later revised and count them, so that the next change to Ask is based on what went wrong.

## Implementation Decisions

**Review status** (Roles' **Review**, the merge gate). A ticket review and a PR review each open with `Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`.
- A blocking finding cites a file and line and the acceptance criterion, spec decision or documented standard it breaks. Anything else is a nit: recorded, never blocking.
- CLEAN means no blocking finding. NOT ASSESSED means the reviewer could not read the diff or the base, or gave no status line.
- The merge gate requires CLEAN for the current head on every ticket review and the PR review.
- This line is the review role's status in the delegate result that `.scratch/t3-environments/spec.md` defines. That spec reuses it and does not define a second one.

**The check rule** (Ask's arbiter paragraph, three sentences). A ruling on a disputed finding, a disputed test or an objection cites its check: a command, a grep, a named source or a mutation. An agent other than the one that made the claim runs it. When no check is possible the ruling says so, and the safer outcome wins: a disputed finding or objection is upheld, a disputed acceptance check counts as `red`, and a test the builder disputes stands (inside a panel or a debate an upheld objection already sends a Large decision on toward the owner and builds a Medium one as `returned`).
- **Confidence.** On a disputed ruling, the arbiter returns high when its check settles the question as worded, and low when the check settles a narrower question or no check was possible. Other rulings report confidence as today, so undisputed rulings are not sent to the owner by this rule. The `escalate` rule reads it as today.

**The turn bound** (run's **Stop**; the sentence leaves **Report**).
- When the tally reaches N minus 3, the lead applies one test: something merged in the last 10 turns, no unit is on its third attempt, and every remaining ticket is unblocked or waits only on a ticket in progress.
- If it passes, the lead grants one extension: remaining tickets times the run's average turns per finished ticket, capped at half of N. It records the evidence. Otherwise, and at the extended bound, the run stops under (b). A further extension is a human entry.
- Units in flight finish under the guard; the lead dispatches nothing new.
- At every stop, not only the bound, the guard stays on until every writer the run dispatched (queued, running, or with a reply that never arrived) has returned or is confirmed stopped. One that can't be confirmed is listed in the final table as pending cleanup, and the guard stays on for it. Today the bound turns the guard off at once.
- A relaunched run counts from zero against the N in its new brief.
- The `/goal` line says so, because its evaluator reads only the conversation.

**The owner's thread** (a new step after launch's **Start**, T3 only; from review-debt 34).
- The thread that launched a run is the owner's thread. The run's lead stays the orchestrator of that run.
- After **Start**, the owner's thread schedules a check on the run thread (every 20 minutes; T3's thread wait returns at once while delegates are pending, so it cannot be the wait). Each check reports the tally and ticket states in a line or two, and relays any owner answer to the run thread.
- When the run stops, it checks the run's claims against evidence (merged PRs, the guard reading `run: none`, the base's suite line), reports the closing list with a recommendation per decision, and deletes the schedule.
- It never dispatches into a live run and never works one of its units. Other work the owner sends it meanwhile is fine.
- **It keeps a clean context.** The owner's thread holds decisions, links and short status, not long work. Attended planning (grilling through `to-tickets`, which need one context) runs in its own planning session: under T3 the owner's thread launches it and gives the owner its link, and in Claude Code the owner opens a new session. Building goes to a run or to `implement-spec`, which gives each ticket a fresh implementer. A result handed back to the owner's thread or to a run's lead is its status line, its evidence lines and its links; the detail stays in the delegate's thread and the tracker.
- In Claude Code without T3 there is one session, which is both.

**The owner-question cap** (`plan --auto`'s **End**). When a plan's sixth `human` entry would be posted, the plan stops asking: it ends with the list and one more entry recommending that the spec be re-scoped at product level. Returned entries and hard stops are not counted.

**Decision review** (run's **Stop**, on the retrospective route; also under `harden`). The run-end retrospective lists each ruling that was later revised (an owner's ✗ or an answer against a recommendation, an upward re-size, a dismissed finding raised again) and counts rulings made, rulings revised and rulings with no check possible. It proposes; it never edits the skill.

## Testing Decisions

- The seam is the existing prose suite. One pinned test per sentence added, each shown red first.
- The three tests that pin the turn bound to **Report** move with the rule to **Stop**; none is deleted without a replacement.
- What the suite can't show is whether these rules help. The first product run's final report is that check: its decision counts, its revised rulings and whether the owner had to ask for status.
- Each ticket's report carries the restatement list for the rule it changes and the state of each caller of the step it edits.

## Out of Scope

- A table of decision types with a test per option, and the failure-outcome table. Cut on 2026-12-04: no product run has shown which rulings go wrong. Both are in `650cfce`.
- Any new tier, size or role in Ask, and any change to the debate or to live sizing, until a product run reports.
- One risk-category list shared by ticket weight, the Security trigger and sizing's gates.
- A second arbiter on a different model.
- Any change to the run guard or to build's **Hard stops**.
- Codex hook trust (review-debt 35): the owner grants it.
- Placing delegates on another machine (Geekom): `.scratch/t3-environments/spec.md`, which builds after this spec and after the first product run.

## Further Notes

- The checkable-objections research examined 21 past objections: 20 could name a check, 15 of them as worded. 17 of the 21 were review findings on prose, so the check rule is well supported for review disputes and a bet for decisions.
- Assumed, each correctable in one reply: the turn-bound numbers (10 turns, half of N); the cap of five owner questions; the 20-minute check; the decision review kept in its short form because the owner asked on 2026-12-04 that the retrospective review decisions.
- A checkable question that matches no sizing clause (the owner's D11 on the decision-sizing spec, first part) stays open. It waits for the product run like the rest of Ask.

## Comments

- 2026-12-05, launching thread: reviewed against `.scratch/t3-environments/spec.md` and its `/adhd` review. Two changes here. The review status line is now the one definition both specs use. The stop rule now holds the guard for every unconfirmed writer at every stop, not only at the bound; this is the local half of that review's second amendment, and it is the same rule the remote stage needs.

- 2026-12-05: tickets 01 to 06 published after the owner approved the slicing ("Go"). All edit `SKILL.md`, so they build in order, one at a time.
- 2026-12-05, ticket 02 review (CLEAN on its own definition: three nits, no blocking finding): the check rule's no-check outcome is now "upheld" at every caller, and the confidence definition covers disputed rulings only. Both are the launching thread's readings of the spec, made so that a panel or debate has one answer and undisputed rulings don't reach the owner through `escalate`; the owner may veto either. Carried nit: the debate bullet and ADR-0003 describe the ruling's shape without the check.
- 2026-12-05: built and merged in PR #25 (squash `aadbc92`). Every ticket review and the PR review ended CLEAN for their heads; full suite 641 passed. Carried nits, none blocking, for the product run to confirm or drop:
  - 01 N1: a NOT ASSESSED review goes to the fixer "with the findings", though it has none. 01 N2: the blocking-finding check's security exclusion.
  - 02 F3 (also PR N5): the debate bullet and ADR-0003 describe a ruling without its check. 02 F5: only a builder's test dispute is covered.
  - 03 F2: "the extended bound" could be read from N or from N minus 3. 03 F3: First turn's guard-off and launch's T3 stop satisfy "at every stop" only implicitly.
  - 06 N1: what a 👍 on the re-scope entry does when the plan resumes, and whether the count restarts. 06 N2: the cap's order against a re-size's sixth entry.
  - PR N1: when a writer is pending cleanup the guard does not read `run: none`; the owner's thread should report the writer and the `off` command. PR N3: the extension's average is undefined when no ticket has finished. PR N4: the README and how-it-works sequence diagrams show neither the owner's thread nor the extension. Recheck N1: GLOSSARY's "as before" has no referent.
