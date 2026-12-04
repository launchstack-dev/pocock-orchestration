# Spec: a checkable test for every ruling that can merge work or stop a run

**Status:** ready-for-agent
**Category:** enhancement
**Blocked by:** `.scratch/decision-sizing/spec.md` merged (both edit Ask in `SKILL.md` and `tests/test_skills.py`).
**Source:** architecture review of 2026-12-04 (direction from the owner: "we have not been setting clean decision criteria for each decision type", and "if we hit the cap should we have a decision point on whether to continue?"), then grilled with the owner the same day. Evidence: `docs/research/checkable-objections-2026-12-04.md` (ticket 06 of the decision-sizing spec).

## Problem Statement

The owner can't tell, from the skill or from a run's record, why a ruling went the way it did.

- An inventory of the skill found 60 points where an agent or a script chooses between outcomes. About 23 have a test someone else could re-run. About 24 name a criterion in words with no test ("hard to reverse", "behavioral integration edits"). About 13 name a decider and nothing else.
- Nine of those 13 are arbiter rulings. Each caller hands the arbiter evidence and none says which evidence leads to which option. One call site, a proof that could not run, has no options at all. One, a builder disputing a review finding, exists only in the T3 adapter.
- Every merge depends on a review being "clean". The word has no definition, no status line and no recorded SHAs. The security review has all three.
- At the turn bound the lead has one option, stop, whatever the run's state. The bound's number is in the `/goal` line and nowhere in the run record. Units still running lose the guard, and a relaunched run resumes the old tally, three turns from its own bound.
- Nothing reviews decisions after the fact. `harden` reviews repeated mistakes; a ruling the owner later reverses teaches the next run nothing.

## Solution

Ask gains one table of **decision types**. Each row names a ruling, its options, the test for each option, the evidence required and where the ruling is recorded. Callers cite a row by name. The arbiter's interface does not change.

Every ruling in the table rests on a **check** someone other than the claimant runs, with the result that would change the ruling written down first. A ruling for which no check is possible says so, and that outcome is counted.

The turn bound becomes a row: the lead grants itself one extension when a progress test passes, and a second is the owner's.

At the end of every run a **decision review** reads the recorded rulings, finds the ones that were later revised, and proposes changes to the table's rows for the owner to approve.

## User Stories

The table

1. As the owner, I want every arbiter ruling to name its decision type, so that I can look up what test it was held to.
2. As the owner, I want each decision type to list its options, so that no ruling can return an outcome the caller doesn't handle.
3. As the owner, I want each option to have a test, so that two arbiters given the same evidence reach the same ruling.
4. As the lead of a run, I want each row to say what evidence I must hand over, so that I don't brief an arbiter that can't rule.
5. As the owner, I want each row to say where its ruling is recorded, so that every ruling can be found after the run.
6. As a reader of the skill, I want the criteria for all rulings in one place, so that I don't have to find nine call sites.
7. As the owner, I want a proof that could not run to have stated options, so that the arbiter isn't asked to "decide what happens next".
8. As the owner, I want the rule for a builder disputing a finding or a test stated in the skill, so that it holds on the Claude-native path and not only under T3.

Checks

9. As the owner, I want every ruling to cite the check it rests on, so that I can re-run it.
10. As the owner, I want the result that would change the ruling written before the check runs, so that a check that answers a narrower question can't be reported as settling the objection.
11. As the owner, I want the check run by an agent that did not make the claim, so that nobody grades their own claim.
12. As the owner, I want "no check possible" to be a visible, counted outcome, so that I know how often rulings rest on judgment.
13. As the owner, I want an uncheckable review finding upheld, so that the cost of doubt is a fixer round and not a bad merge.
14. As the owner, I want an uncheckable decision to follow its size, so that a Large one reaches me.
15. As the owner, I want the arbiter's confidence tied to its check, so that "low" means something I can verify.

Review status

16. As the owner, I want each review to open with a status line naming the head and base it read, so that the merge gate can check the review belongs to the head being merged.
17. As the owner, I want a blocking finding to cite the file, line and the criterion or standard it breaks, so that a fixer and an arbiter can check it.
18. As the owner, I want nits recorded but not blocking, so that style remarks can't stall a merge.
19. As the owner, I want a review that could not read the diff to say NOT ASSESSED, so that silence is never read as clean.

Failure outcomes

20. As the lead of a run, I want one table that says, for a ticket, a PR and a unit, which counter applies, its cap, who decides and what record a park leaves, so that I don't assemble it from five paragraphs.

The turn bound

21. As the owner, I want the lead to extend a run that is making progress when it reaches the bound, so that a run two tickets from done doesn't stop to wait for me.
22. As the owner, I want a run that is not making progress to stop at the bound, so that it can't spend turns going nowhere.
23. As the owner, I want the lead limited to one extension of a stated size, so that I approve any overrun beyond it.
24. As the owner, I want the bound, the estimate behind it and any extension in the run record, so that I can compare planned turns with actual.
25. As the owner, I want units still running at the bound to finish under the guard, so that no agent works unguarded.
26. As the owner, I want a relaunched run to count from zero against a new bound, so that a resume isn't three turns from stopping.
27. As a reader of the skill, I want every stop rule in run's **Stop**, so that one step answers "when does a run end".

Decision review

28. As the owner, I want a review of the run's rulings at the end of every run, so that decisions are examined and not only mistakes.
29. As the owner, I want each revised ruling traced to the row that decided it and to what was wrong (the test, the check chosen or the evidence handed over), so that the fix goes to the right place.
30. As the owner, I want counts per row of rulings made, rulings revised and "no check possible", so that I can see which rows are weak.
31. As the owner, I want changes to a row proposed to me with the revisions that support them and the exact new wording, so that I approve a change with one reply.
32. As the owner, I want a row revised twice for the same reason marked overdue, so that repeat failures are the first thing I see.
33. As the owner, I want the review never to edit the table itself, so that the thing grading decisions doesn't rewrite its own rules unattended.

## Implementation Decisions

**Where it lives.** One table in autopilot's `## Ask`, under the arbiter. Callers keep their sentences and cite a row by name. Autopilot's own, because no pack sets criteria for an arbiter. ADR-0003 stands; its list of callers is brought up to date.

**The check rule** heads the table and applies to every row.
- A ruling cites its check: a command, a grep, a named source, or a mutation.
- The result that would change the ruling is written before the check runs.
- An agent other than the one that made the claim runs it. The arbiter rules on the output.
- When no check is possible the ruling says `no check possible` and why. A disputed review finding is then upheld. A decision then follows its size.
- **Confidence.** The arbiter returns high when its check settles the question as worded, and low when the check settles a narrower question or no check was possible. The charter's `escalate` rule reads that value as it does today.

**The rows.**

| Decision type | Options | Test |
|---|---|---|
| Failed proof or review on a PR | continue · park · scrap | Scrap: two departures of the same kind, or casts needed to compile (as today). Park: the fixer cap is spent, the same finding survived two fixer rounds, or the fix needs a decision the spec does not make. Otherwise continue. |
| Panel answer | recommended · red team's alternative | The alternative wins only if an upheld objection names a charter line or a spec decision that the recommendation breaks and the alternative does not. |
| Debate objection | upheld · dismissed | Upheld if its check shows the recommendation breaks a charter line, a spec decision or a stated constraint. One objection per ruling (the owner's D4 on the decision-sizing spec). The surviving objection is each one upheld in the third round; a round with no objection is consensus and runs no arbiter; the asker revises the recommendation, changing only what the upheld objections require; consensus is recorded where the `agent` tier records (D5, D6). |
| `--auto-grill` answer | approve · send to the owner | Approve if it contradicts no charter line, ADR or `CLAUDE.md` rule. |
| Grilling's close | frontier empty · name the open branch | Empty when every step in `docs/flows.md` has a recorded decision or an open entry and the last round left no unanswered question. |
| Slicing approval | publish · publish the alternative | The panel row's test. A `returned` slicing publishes the arbiter's choice and links the other as a comment on the spec, with no redo ticket (D7). |
| Disputed acceptance check | holds · red | Red if the verifier names a case where the Success measure is false and the check still passes. |
| Disputed review finding | uphold · dismiss | Uphold if it reproduces at the candidate SHA with a command or a file and line. Dismiss if it is outside the diff, or a named test already covers it and passes. |
| Disputed test (builder against TDD worker) | stands · removed | Stands if it asserts a behaviour in the ticket's acceptance criteria at the ticket's seams. Removed if it asserts an implementation detail. |
| Proof could not run | retry · park | Retry once. A second miss parks. Nothing merges on a miss. |
| Turn bound | extend · stop | See **The turn bound**. |

**Review status.** A ticket review and a PR review each open with `Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`.
- A **blocking finding** cites a file and line and the acceptance criterion, spec decision or documented standard it breaks. Anything else is a **nit**: recorded, never blocking.
- **CLEAN**: no blocking finding. **FINDINGS**: one or more. **NOT ASSESSED**: the reviewer could not read the diff or the base, or returned no status line.
- The merge gate requires CLEAN for the current head on every ticket review and the PR review. The line and both SHAs go in the checkpoint.
- The dispute rule moves from the T3 adapter into Roles' **Review**; the adapter cites it.

**Failure outcomes.** One table in Roles' **Attempts** replaces the scattered statements. It states today's rules and changes none.

| Scope | Counter | Cap | Who decides | Record on park |
|---|---|---|---|---|
| Ticket | attempts | 3 | the rule: fixer until the cap, then park | human entry |
| PR | fixer runs after the PR exists | 5 | the arbiter, by the failed-proof-or-review row | human entry with the findings |
| Security status other than CLEAN | none | none | the rule: park, no arbiter | human entry |
| Run unit | attempts | 3 | the rule | human entry |

**The turn bound.** Run's **Stop** owns it; the sentence leaves **Report**.
- **When:** the tally reaches N minus 3.
- **Continue test**, all three: something merged to the integration branch or the base in the last 10 turns; no unit is on its third attempt; every remaining ticket is unblocked or waits only on a ticket in progress.
- **Extension:** remaining tickets times the run's average turns per finished ticket, capped at half of N.
- **Who:** the lead grants one extension and records the test's evidence. At the extended bound, or when the test fails, the run stops under (b). A further extension is a human entry.
- **Units in flight** finish. The lead dispatches nothing new, and the guard stays on until they return.
- **Relaunch:** a resumed run counts from zero against the N in its new brief.
- **The `/goal` line** carries the rule, because the evaluator reads only the conversation: "If not done by about N turns, stop under (b), or after one extension granted under run's Stop."
- **Record:** N, the estimate's inputs (tickets, expected review rounds) and any extension with its evidence go in the first checkpoint and the final table.

**Decision review.** A step in run's **Stop**, after the final verifier and before the final status, on the retrospective route. It also runs under `harden`.
- It reads the run's recorded rulings and these revision signals, each visible in the tracker: an owner's ✗ on a `returned` entry; an owner's answer against a recommendation or a ruling; a decision re-sized upward; a dismissed finding raised again against the same file and rule; a fix ticket whose source is a merged PR's criterion; a reviewer's note that a ruling's check was the narrower kind.
- For each revision it writes one line: the row, what the check said, and whether the fault was the test, the check chosen or the evidence handed over.
- It reports, per row: rulings made, rulings revised, `no check possible`.
- A proposed change to a row is one human entry with the supporting revisions and the row's exact new wording. A 👍 makes it a `ready-for-agent` ticket. The review never edits the skill.
- A row revised twice for the same reason has its entry marked overdue and listed first.
- The run-end retrospective that the T3 adapter and ADR-0001 already require is named in **Stop**, and this review is part of it.

## Testing Decisions

- A good test here fails when the rule's sentence is deleted and reads the skill by section and step name.
- The seam is the existing prose suite over the skill, the adapter, the glossary, the README and `docs/`. No new seam and no script.
- One mutation-checked test per row and per rule: every arbiter call site names a row that exists; every row has options, a test and a record; the check rule's four clauses; the confidence definition; the status line and its three values; the merge gate reads CLEAN for the head; the failure-outcome table's four scopes; each clause of the turn-bound row; the `/goal` line's extension clause; the decision review's signals, counts, proposal form and the rule that it never edits the skill.
- The three tests that pin the turn bound to **Report** move with the rule to **Stop**; none is deleted without a replacement.
- Prior art: the Ask tests from the `ask-module` spec, and the security status line's tests from the `security-review` spec.
- Each ticket's report carries the restatement list for the rule it changes and the state of each caller of the arbiter, the merge gate and **Stop**.
- Glossary: decision type, check, blocking finding, nit, decision review; the arbiter's entry lists its callers by row.
- Nothing here exists only in a deployed environment.
- What the suite can't show is whether the tests in the rows are the right ones. The decision review's counts after the first two runs are that check.

## Out of Scope

- The other 24 or so decision points that name a criterion without a test ("too big for one PR", "touches no user flow", "the same failure twice"). They get tests when one goes wrong.
- One risk-category list shared by ticket weight, the Security trigger, `escalate`, the merge gate and sizing's gates. It follows the decision-sizing spec and gets its own review.
- Replacing the arbiter's confidence and the `escalate` rule with size alone.
- A second arbiter on a different model.
- Any change to the run guard or to build's **Hard stops**.
- Who the owner's point of contact is during a run (review-debt 34).

## Further Notes

- The checkable-objections research examined 21 objections from three past disputes: 20 could name a check, 15 of those as worded and 5 only for a narrower question, and 1 could name none. Its own limits: 17 of the 21 are review findings on prose, and only one dispute was a decision panel. The check rule is well supported for review disputes and a bet for decisions.
- Cost: one more delegate run per disputed ruling, and unsettleable decisions reach the owner more often than today.
- Most revision signals depend on the owner answering entries. A run whose entries are all 👍 unread produces a review that says every decision was right.
- Settled with the owner on 2026-12-04: the table covers the arbiter's rulings plus review status, the turn bound and failure outcomes; every row requires a check; the decision review proposes and the owner approves; the lead grants one extension.
- Assumed on the owner's "yes go", each correctable in one reply:
  1. The review status line and the blocking-finding definition as written above.
  2. The failure-outcome table restates today's rules without changing a cap or a decider.
  3. Confidence is kept and defined by the check, not deleted, because the owner kept the default `escalate` rule on 2026-12-04.
  4. The numbers in the turn-bound row: 10 turns, half of N.

## Comments
