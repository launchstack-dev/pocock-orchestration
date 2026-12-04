# Checkable objections: how many past objections could name a check

Date: 2026-12-04. Ticket: `.scratch/decision-sizing/issues/06-measure-checkable-objections.md`. Spec: `.scratch/decision-sizing/spec.md`, **Two measurements, no rules** and **Further Notes**; stories 31 and 32. This measures. It changes no skill text.

**Question.** In past panel and review disputes, how many objections could have been written as a claim, a check that settles it, and the result that would change the answer? The answer bears on whether a Large decision's debate (spec, **The debate (Large)**) should replace rounds two and three with checks.

## Result

| | Count |
|---|---|
| Objections rewritten | 21 |
| Checkable | 20 |
| Unsettleable | 1 |
| Checkable, but the check settles only a narrower question than the objection | 5 of the 20 |
| Checkable as worded | 15 of the 20 |

By dispute:

| Dispute | Kind | Objections | Checkable | Narrower | Unsettleable |
|---|---|---|---|---|---|
| A. pocock-orchestration PR #7 | review findings, arbiter ruled | 6 | 6 | 1 | 0 |
| B. pocock-orchestration PR #8 | review findings over three rounds, arbiter ruled each | 11 | 11 | 3 | 0 |
| C. product repo A #71 (private) | planning panel: red team and arbiter | 4 | 3 | 1 | 1 |

**The risk the review named: a cheap check that settles a narrower question than the objection.** It happened 5 times in 20. In each, the cheap check (a grep, a mutation, a read of a decision or a ticket's scope) would have confirmed the objection's fact, yet the ruling turned on something else. The record states that something else for B6 and B10 (scope) and C4 (ticket order). For A2 and B4b the record gives no reason, so what it turned on (whether an earlier owner decision still applies after another fix, which copy of a rule governs) is my inference.
- A check-only round would have read all 5 as upheld.
- The arbiter dismissed 2 of them (A2, B4b) and deferred 2 (B6, B10). The owner then merged B10's PR as is.
- The fifth (C4) was upheld, but the arbiter's answer also reversed two tickets' order, which the check does not settle.

So the check must be run against the objection as worded, and its result must say which question it settled. See A2, B4b, B6, B10 and C4 below.

## Method

1. **Where I looked.** This repo's trackers (`.scratch/*/spec.md` and `.scratch/*/issues/*.md`, their `## Comments` and run tables), `.scratch/architecture-review-2026-12-03/issues/05-ask-mode-table.md`, and the review bodies on merged PRs #7 and #8 (`gh api repos/orloworks/pocock-orchestration/pulls/<n>/reviews`). Then, read-only, a local clone of product repo C (no panel records found in its files or log) and a local clone of product repo A (its ADRs 0010 to 0019 record panel decisions; the objections are only in its GitHub issue comments).
2. **What counts as a dispute.** A recommendation, at least one objection against it, and a recorded ruling.
   - For a review, the recommendation is the PR at the reviewed head, as built.
   - For a panel, it is the planner's recommended answer.
3. **What counts as one objection.** One numbered review finding, or one red-team line. A finding is split only where the ruling split it (A2/A6, B4a/B4b). Not counted:
   - "Not blocking" notes and "Not raised" notes. They do not object to the answer, and the spec's cynics report only objections that would change it.
   - A panel question whose red team raised no objection (#71 Q3).
4. **The rewrite.** For each objection I wrote:
   - the claim;
   - a check that would settle it: a command, a measurement, a named source, or a spike of both options;
   - the result that would change the answer.
5. **The marks.** Each objection is **checkable** or **unsettleable**. An objection is **unsettleable** when no check available before the decision could change it, for example because it turns on the owner's preference or on user behaviour no one can measure yet. A checkable objection is marked **as worded** or **narrower**. **Narrower** means the cheap check settles a question smaller than the one the ruling turned on.
6. **I did not run the checks.** I judged whether each one could be named and what it would settle. Where the record shows a check was in fact run (a reviewer's grep, a mutation, a test that now exists), I say so.
7. **Sample and bias.**
   - Three disputes, chosen by hand, are a small sample. No rate here generalises.
   - 17 of the 21 objections are review findings on a repo of prose and prose tests. Those claims are about text, so they are cheap to check, and they push the checkable share up.
   - The debate rule applies to Large *decisions*. Only dispute C is a decision panel, and it has 4 objections. One of those 4 is unsettleable.
   - All three disputes come from 2026-11-25 to 2026-12-03 runs by one operator's autopilot.
8. **Why these three.**
   - **A (PR #7)** is the dispute in this repo where the arbiter's ruling dismissed part of the review. Its two dismissals test whether a check would have agreed with the ruling.
   - **B (PR #8)** is the only dispute on record that ran three rounds. That is the exact shape the rule would change.
   - **C (#71)** is the only past decision panel with its red team's objections and the arbiter's amended answers recorded. It is the kind of question a Large debate answers.
   - Product repo A's pricing decision (#42) was considered and not picked: it went to the owner, and no red-team objection is recorded.
   - The `/adhd` review of this spec's design (`05-ask-mode-table.md`, "spec filed") was considered and not picked: the record keeps its two corrections but not the objections or a ruling.
9. **Public file.** Product repo A is private (`gh repo view` → `PRIVATE`), so dispute C is described neutrally: no code, no prices, no customer data, no links into that repo. No dispute here concerns a guard or runner script.

## Dispute A: PR #7, cite steps by name, fold `--effort` into ticket weight

- **Recorded:** review https://github.com/orloworks/pocock-orchestration/pull/7#pullrequestreview-6172647783 (changes requested at `063810f`); recheck review 6172779627 (clean at `57da10a`); ruling in `.scratch/named-steps/spec.md`, run table, row "PR #7 | arbiter".
- **Recommended:** merge the PR as built at `063810f`.
- **Ruling:** continue, fixer round 2: fix findings 1 to 4; the spec's disposition table governs over ticket 04's prose; reject per-step skip notes and "pins exact words"; defer the regex and citation-list cleanup to review-debt 18. The arbiter recorded no per-objection reason.

| # | Claim | Check | Result that would change the answer | Mark | Ruled |
|---|---|---|---|---|---|
| A1 | The pstack skip rule (SKILL.md:16) and Prove's "cannot run it is a miss, nothing merges" (:242) together mean a `--prove` build without pstack can never merge | Read the two sentences together. Spike: a `--prove` build on a machine without pstack, to see whether it reaches the merge gate | The Prove step exempts a skipped step, or the spike merges | checkable, as worded | upheld |
| A2 | Owner decision K asked for a one-line skip note on each pstack step; one global paragraph leaves harden's **Reflect and correct** reading as unconditional | Named source: ticket 05's decision K. Cold-read spike: fresh agents read harden without pstack and say whether they run Reflect | Decision K does not ask for per-step notes, or fresh readers all skip Reflect | checkable, **narrower** | dismissed |
| A3 | The pstack skip rule and `## Ticket weight` are autopilot's own rules but are not declared as such | Grep the own-rules lists at SKILL.md:10 and CLAUDE.md "Working in this repo" for both | Both are listed, or a pack skill owns them | checkable, as worded | upheld |
| A4 | The README still says pstack is required, against SKILL.md and decision K | Grep README's pack table and setup line for "pstack" | The README already marks pstack optional | checkable, as worded | upheld |
| A5 | Five assertions and one test that the spec's disposition table marks "drop" are still in the suite | Diff the disposition table's "drop" rows against `tests/test_skills.py` | None of the dropped strings is asserted | checkable, as worded | upheld |
| A6 | Two tests pin exact words, against ticket 04's "no assertion is a sentence longer than a token" | Named source: the disposition table's rows for those two tests, under the run rule that the spec wins over the ticket | The table marks them drop or re-key | checkable, as worded | dismissed |

**A2 is the narrower case.** Reading decision K confirms the claim: the owner did ask for per-step notes. Yet the arbiter dismissed the objection, and the record gives no reason. The likely deciding question is whether fix A1, which made `--prove` require pstack, removed the need for the notes. Reading decision K does not settle that. A check-only round would have upheld A2 against the ruling, or the ruling dismissed an owner decision without saying why. The record cannot tell which. Either way, the check and the ruling answered different questions.

## Dispute B: PR #8, `/autopilot verify` owns the verify skill

- **Recorded:** round 1 review https://github.com/orloworks/pocock-orchestration/pull/8#pullrequestreview-6173372841 (at `fa1700f`); round 2 review 6173480494 (at `e7c2b04`); round 3 review 6173573874 (at `a73cf15`). Rulings are in `.scratch/verify-lifecycle/spec.md`, run table, rows "PR #8 | arbiter" and "recheck". The deferrals are in `.scratch/review-debt/issues/20-flows-says-verify-map.md` and `21-pin-four-verify-lifecycle-rules.md`.
- **Recommended:** merge the PR as built at each reviewed head.
- **Rulings:**
  - Round 1: continue; fix 1 to 5 and 7; reject the build-side "goes on"; defer 6 to review-debt 20.
  - Round 2: continue, both findings fixed.
  - Round 3: the code is sound and the four untested rules are new scope, deferred to review-debt 21. The PR parked, and the owner merged it as is.

| # | Round | Claim | Check | Result that would change the answer | Mark | Ruled |
|---|---|---|---|---|---|---|
| B1 | 1 | The 3-day half of the staleness rule cannot be computed: the step's `git log -1 --format=%h` prints no date | Run the step's command on any repo | It prints a date | checkable, as worded | upheld |
| B2 | 1 | Prove still says harden refreshes the skill, against spec decision 1(b) and ADR-0002 | Grep Prove; read decision 1(b) | Prove names `/autopilot verify` as the refresher | checkable, as worded | upheld |
| B3 | 1 | Plan still says build makes the verify skill the branch's first commit, which the spec changed to "before any ticket lands" | Grep the plan bullet; read the spec's "Inconsistency fixed" | The bullet already matches | checkable, as worded | upheld |
| B4a | 1 | The verify section does not say a blocked refresh goes on, against spec story 7 | Grep the verify section; read story 7 | The section says to go on | checkable, as worded | upheld |
| B4b | 1 | Build's check never says to continue after a blocked refresh | Grep build's **Verify-skill check** for "continue" | Build already says it | checkable, **narrower** | dismissed |
| B5 | 1 | Three tests pass on a wrong document | Mutation: delete each rule's clause and run the test | Each test goes red | checkable, as worded | upheld |
| B6 | 1 | `skills/flows/SKILL.md:63` says "the `verify-*` map", against GLOSSARY | Grep flows | flows already says "verify skill" | checkable, **narrower** | deferred (outside the diff) |
| B7 | 1 | The staleness and direct-refresh rule is autopilot's own but is not on the CLAUDE.md list | Grep the list; look for a pack skill that defines staleness | It is listed, or pstack defines when to refresh | checkable, as worded | upheld |
| B8 | 2 | The build report has no place for a blocked refresh, and setup and a direct call name no report | Read the report list at SKILL.md:263. Spike: walk a blocked refresh through setup, build and a direct call | Each path names where the blocker is reported | checkable, as worded | upheld |
| B9 | 2 | Two round-1 tests pass on text that breaks the spec (bare tokens "each" and "never"; a case mismatch) | Mutation: delete "or if the skill has never been committed" and run the test | The test goes red | checkable, as worded | upheld |
| B10 | 3 | Four spec rules can be deleted with the suite green | Mutation: delete each of the four clauses and run the suite | Any deletion turns the suite red | checkable, **narrower** | deferred as new scope; owner merged |

**B4b, B6 and B10 are the narrower cases.** In each, the cheap check confirms the fact: the sentence is absent, the old wording is there, the rule is untested. The ruling turned on another question, recorded for B6 and B10 and inferred for B4b:
- **B4b (inferred; the record says only "reject build-side 'goes on'"):** where the rule should live. The verify section would be its one copy, so build need not repeat it.
- **B6 (recorded in review-debt 20):** whether the fix belongs in this PR, since the line is outside the diff.
- **B10 (recorded in review-debt 21):** whether the spec's Testing Decisions required these tests. They did not, so the tests are new scope.

Each deciding question could itself be checked against a named source: the spec's interface sentence, the PR's diff, the spec's Testing Decisions. The grep or the mutation alone would have upheld all three.

**What rounds two and three found.** B8 and B9, the round-2 objections, are defects in round 1's fixes. Round 1's own checks, run against the fixed head, would have caught them:
- B9 is B5's mutation, run again on the new tests.
- B8 is B4a's spike, followed through to the report.

B10, from round 3, is new scope that the ruling then set aside. In this one three-round dispute, checks in place of rounds two and three would probably have reached the same merge one round sooner. That is one dispute, and the claim is a reading of the record, not a replay.

## Dispute C: product repo A #71, a prepaid credit bundle (private repo)

- **Recorded:** the decision-trail comment on product repo A's issue #71 (2026-11-27), with the result in that repo's ADR-0019, whose status says the decision came from a panel of a red team and an arbiter, with no owner input. One round, with four panel questions batched.
- **The question:** how a host's prepaid party credits are stored, bought and spent, and how the work is sliced into tickets.
- **Recommended:**
  - store the balance as one field on the host, with no payments table and every purchase tied to one party;
  - spend a credit with one tap;
  - build the pack as one ticket after the page ticket.
- **Ruling:** the arbiter amended the recommendation on every question that drew an objection:
  - deleting a party first expires its open payment sessions, failing closed;
  - each spend carries a fresh token that the deduction must match;
  - a spend asks the host to confirm first;
  - the server ticket is cut out, the page part is folded into the existing page ticket, and the order is reversed.
- **Confidence:** the arbiter rated each answer high, and the confirm prompt medium-high. Q3 drew no objection.

| # | Claim | Check | Result that would change the answer | Mark | Ruled |
|---|---|---|---|---|---|
| C1 | Deleting a party while its payment session is still open loses the host's money | Spike against the test payment fake or a sandbox: open a session, delete the party, complete the payment, and see whether the host ends up refunded or with a credit | The payment is refunded, or credited, by the paths already designed | checkable, as worded | upheld (amended) |
| C2 | A double tap on spend takes two credits | Parallel-request test: two spends at once against a balance of one or more | Exactly one credit is taken. The repo now has this test, written to fail without the fix | checkable, as worded | upheld (amended) |
| C3 | Spending with no confirm is irreversible, and a mis-tap on a rehearsal copy costs a credit | Irreversibility is checkable: read the design for any path that returns a spent credit (none). Whether mis-taps happen often enough to justify a confirm step is not | Real hosts mis-tap often enough, or seldom enough, to matter | **unsettleable** | upheld (amended) |
| C4 | The proposed slicing builds the Guests panel and its browser spec twice | Read the scope of the page ticket and of the proposed pack ticket; list the files and specs each would touch | No shared file or spec | checkable, **narrower** | upheld (re-sliced) |

**Why C3 is unsettleable.** Its deciding part is how real hosts behave, and no host had used the product when the decision was made. The arbiter settled it with the charter's tie-break: ties go to the more reversible option. That is a rule, not a measurement. The checkable half, that a spent credit has no way back, is true, but it does not decide alone whether a confirm step is worth its friction.

**Why C4 is narrower.** The check proves the overlap. The ruling's answer also chose to reverse two tickets' order because the page ticket had not started. That is a sequencing judgment the file overlap does not settle.

**C1 is marked as worded, with a caution.** The as-built ADR also refunds a payment whose party is already gone, so the spike might show that the money is not lost, only refunded. That result would change the objection from "loses money" to "charges then refunds", a UX cost. The arbiter's stated reason was different: fix it now in shared code, because a later fix would be a schema change. That reason is about cost and is not checkable the same way.

## What this does not show

- **Whether checks reach the right answer more often than debate does.** The spec's **Further Notes** asks whether multi-round debate converges on the right answer or only on agreement. Here, 20 of 21 objections could name a check. That shows checks could replace argument for most objections in this sample. It does not show that the rulings were right: no ruling was later reversed, and none was tested against an outcome.
- **The arbiter's reasons.** The rulings in A and B record the action taken, not a one-line reason per objection; the spec's debate requires one. The record does give a reason for A6 (the spec's disposition table governs over the ticket) and, in the review-debt tickets, for the deferrals B6 and B10. For the two dismissals among the narrower cases, A2 and B4b, it gives none, and the deciding questions named for them above are inferred.
- **Rounds are not the debate's rounds.** Dispute B's three rounds are review-and-fix rounds (a reviewer, the arbiter, then a fixer), not the spec's debate rounds of two fresh cynics and the arbiter, so "checks in place of rounds two and three" there is a reading across the two shapes.
- **How a decision-only sample would come out.** The only decision panel gives 1 unsettleable in 4. A larger set of Large decisions, rather than review findings, would very likely show a higher unsettleable share, because decisions turn on preferences and futures more often than text does.

## Recommendation

**For** replacing rounds two and three with checks, on two conditions:
- each upheld objection's check runs against the objection as worded, and its result names the question it settled;
- an upheld objection that cannot name a check goes to the owner instead of to another round.

Reason: 20 of 21 objections could name a check, and in the one three-round dispute, rounds two and three found what round one's own checks would have caught.
