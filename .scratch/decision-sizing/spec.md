# Spec: size each unattended decision, then debate in proportion

**Status:** ready-for-agent
**Category:** enhancement
**Source:** the owner's revision in `.scratch/architecture-review-2026-12-03/issues/05-ask-mode-table.md` (2026-12-04), reviewed with `/adhd` the same day. Evidence: `docs/research/autonomous-design-decisions-2026-12-03/` (report 1, verified) and `docs/research/autonomous-spec-design-2026-12-04/` (report 2, unverified outline). Claim IDs point into each report's `ledger.md`.

## Problem Statement

An unattended plan stalls on decisions, or settles them too cheaply, and the owner can't tell which will happen.

- With no charter, every unattended question is `human`, so the first design question parks its branch. One run waited 43 hours on a decision the owner then accepted as recommended.
- With a charter, the Autonomy tier is picked by topic. A topic says nothing about what a wrong answer costs: a "naming" question can fix a persisted field, and a "data model" question can be a one-line change behind a seam.
- Every `panel` question gets the same effort, one red-team round, whether a wrong answer costs one ticket or the whole build.
- A `returned` decision is priced as one ticket's redo when it is made. Nothing stops later tickets from stacking on it, so the owner's ✗ can cost many redos.
- The arbiter's own high or low confidence decides escalation. Model confidence is miscalibrated (report 2, C47) and self-judgment is biased (report 1, C24 to C26).

## Solution

Ask gets one more step before it picks an Autonomy tier: a **sizer** sizes the decision by what a wrong answer costs, using tests that can be checked against the repo and the tickets. The size sets how much debate the decision gets and what happens when the debate does not settle.

| Size | Test | Process | No consensus |
|---|---|---|---|
| **Gated** | Matches a named gate: money movement, live data, a deploy, secrets, auth, a public contract used outside the repo | The owner decides. A Medium-size panel prepares the recommendation. | n/a |
| **Large** | Changes persisted data shape, adds or changes a seam another region builds on, or three or more tickets or later decisions depend on it | A debate: two fresh cynics and the arbiter per round, up to three rounds | The owner decides; its branch waits and the rest of the frontier goes on |
| **Medium** | Sits behind one named seam, and a wrong answer costs one ticket's redo | Today's panel: one red team and the arbiter | Built behind its seam as `returned` |
| **Small** | Naming, file layout, a library already in the stack | The agent accepts the recommended answer and records the assumption | n/a |

A size is not fixed at birth. When later tickets come to depend on a decision, it is sized again, and a decision that has grown gets the larger process before more work is built on it.

The owner sees, on every decision the run made for them, its size, the test that fired and what it cites. A decision reaches the owner only when it is Gated or when a Large debate ends without consensus.

## User Stories

Sizing

1. As the owner, I want every unattended decision sized by the cost of choosing wrong, so that effort goes where a mistake is expensive.
2. As the owner, I want the size to come from tests I can check (does it touch persisted data, is it a seam others build on, how many tickets depend on it), so that I can audit a size without trusting a model's judgment.
3. As the owner, I want sizing done by an agent other than the one asking, so that the asker can't size its own question small.
4. As the owner, I want a tie between two sizes to take the larger, so that errors lean toward more scrutiny.
5. As the owner, I want every size to cite the test clause that fired and the file, ticket or decision that satisfied it, so that a second reader reaches the same size from the same inputs.
6. As the owner, I want a question the sizer can't test to come back as unsizable and be treated as Large, so that vague wording can't buy a small size.
7. As the lead of a run, I want the sizer's result in a fixed shape (size, clause, citation), so that I can route the question without interpreting prose.

Gates

8. As the owner, I want money movement, live data, deploys, secrets, auth and public contracts used outside the repo to reach me whatever a debate says, so that no agent settles them.
9. As the owner, I want a Gated question to arrive with a recommendation already prepared and red-teamed, so that I can answer in one reply.
10. As the owner, I want my charter's Autonomy lines to keep working as pins on a topic, so that I don't rewrite a charter to adopt sizing.
11. As the owner, I want a charter pin and a size that disagree to resolve to the stricter of the two, so that neither can lower the other.

Debate

12. As the owner, I want a Large decision debated by fresh agents briefed as cynics, so that the recommendation meets real opposition.
13. As the owner, I want each cynic to see the question, options and evidence but not the asker's reasoning, so that they aren't anchored.
14. As the owner, I want one cynic in each round briefed to name an option missing from the list, so that the asker's framing doesn't decide the outcome.
15. As the owner, I want consensus to mean no surviving objection that would change the answer, not a vote, so that agreement by majority can't pass a real problem.
16. As the owner, I want every objection that was dismissed listed with the reason, and never dismissed by the agent that proposed the answer, so that I can see what was argued away.
17. As the owner, I want a further round to run only when an objection survived, and at most three rounds, so that a debate can't loop.
18. As the owner, I want each debate to return the other decisions its answer constrains, so that a choice that fixes later ones is sized with them counted.
19. As the owner, I want a Large decision that reaches consensus to be accepted and built without waiting for me, so that the run keeps going.
20. As the owner, I want a Large decision with no consensus after three rounds on my decision list with the surviving objection quoted, so that I rule on the actual disagreement.

Medium and `returned`

21. As the owner, I want a Medium decision with no consensus built behind its seam as `returned`, so that a one-ticket question can't stall a run.
22. As the owner, I want a `returned` decision sized again when a second ticket comes to depend on it, so that my ✗ never costs more than the size I was shown.
23. As the owner, I want a `returned` decision that has grown to go through the Large debate before the second ticket builds, so that work doesn't stack on an unapproved answer.

Live sizing

24. As the owner, I want each ticket to list the decisions it depends on, so that dependents can be counted and not guessed.
25. As the lead of a run, I want to re-count each recorded decision's dependents whenever tickets are written or a new decision cites an old one, so that a decision that became a seam is caught.
26. As the owner, I want a decision that crosses into Large reopened before any further ticket builds on it, so that the debate happens while changing it is still cheap.
27. As the owner, I want a reopened decision's debate to treat the answer already built as one option among the others, so that the debate doesn't simply ratify what exists.

No charter

28. As the owner of a repo with no charter, I want unattended questions sized and settled the same way, with the default gate list, so that a run doesn't park on its first design question.

Record

29. As the owner, I want each decision's size, clause and citation written where the decision is recorded (the ADR, the glossary note, the build report or the decision-list entry), so that the morning review shows why each decision got the scrutiny it got.
30. As the owner, I want the number of decisions per size, and the number re-sized upward, in the run's final report, so that I can judge how much to trust the run.

Plan approvals

33. As the owner, I want the seam check and the ticket breakdown approved by the sized process during an unattended plan, so that a plan reaches its tickets without waiting for my 👍.
34. As the owner, I want the breakdown red-teamed for granularity and blocking edges before it is published, so that an unattended slicing still gets a second reader.

Measure before adding more

31. As the owner, I want to know how many decisions past runs made without declaring them, before a detector rule is written, so that the rule is sized to a measured problem.
32. As the owner, I want to know how many objections in past debates could have named a check that settles them, before debate rounds are replaced with checks, so that the change rests on evidence.

## Implementation Decisions

**Where it lives.** All of it is prose in autopilot's `## Ask`, with its callers and restatements updated. No new script. Ask stays the single owner; this is autopilot's own rule because no pack sizes a decision.

**Size selects the tier.** Sizing runs first, for every unattended ask. Size maps to the existing tiers: Gated → `human`, Medium → `panel`, Small → `agent`. Large is a new tier, `debate`. The four existing tier definitions keep their meaning.

**Charter lines are pins.** A charter Autonomy line still matches by topic. The effective tier is the stricter of the line's tier and the size's tier, in the order human, debate, returned, panel, agent. A `returned` line keeps its meaning: the panel answers and the plan goes on. The charter template gains a `debate` line (default: empty, sizing decides) and its default `human` line gains secrets and auth.

**No charter.** The rule "with no charter, every unattended question outside `--auto-grill` is `human`" is replaced: sizing applies with the default gate list. `--auto-grill`'s own rules (a new seam goes to the human; with no charter, deleting an owner-facing command or flag, or contradicting an ADR or `CLAUDE.md`, goes to the human) stand until architecture-review 05 folds that flag.

**The sizer** is a fresh delegate on the arbiter route with its own brief. It is a second role on that route, not a change to the arbiter's interface, so ADR-0003 stands. It receives the question, the options, and the tickets and decisions that cite the question; it never receives the asker's reasoning or recommended size. It returns one size, the test clause that fired, and the file, ticket or decision that satisfies it. If no clause can be checked from what it was given, it returns `unsizable`, which is treated as Large. Where two clauses fire, the larger size wins.

**The debate (Large).** One round is two fresh red teams on the heavy-review route, each briefed as a cynic, plus the arbiter. Both get the charter when there is one, the question, the options with the recommended one marked, and the evidence. One is also briefed to name the option missing from the list. Each reports only objections that would change the answer. The arbiter rules each objection upheld or dismissed with a one-line reason; an objection raised by the proposer's own side is not counted, and the asker never dismisses. Consensus is a round in which no objection is upheld. An upheld objection revises the recommendation and starts the next round with fresh cynics, who get the revised recommendation and the upheld objections. After the third round without consensus the question follows the `human` tier with the surviving objection quoted. Cost: at most nine delegates per Large decision.

**Constrained decisions.** The arbiter's ruling on a Large or Medium decision lists the other decisions its answer constrains. Each listed decision is sized with that dependency counted.

**Dependents are declared.** Each ticket carries a `Decisions:` line naming the ADRs and decision-list entries it depends on. `to-tickets` writes tickets; autopilot's **Spec and slice** step adds the line, as it already adds ticket weight.

**Live sizing.** The lead re-counts dependents when tickets are written, when build's **Show the order** runs, and when a new decision cites a recorded one. A recorded decision is sized again when its dependents reach three, or reach two for a decision recorded as `(returned)` and not yet approved. A decision that moves up a size gets that size's process before any further ticket that names it starts. Tickets already built are not undone by the re-size itself; the debate's options include the answer as built.

**The record.** Wherever Ask records an answer today, it adds one line: `size: <size> (<clause>; <citation>)`. The decision-list entry template gains the same line. The run's final report counts decisions per size and re-sizes upward.

**Plan approvals are sized too.** `to-spec`'s seam check and `to-tickets`' slicing approval already go through Ask under `plan --auto`. They are sized like any other ask and never go to the owner by default. The seam check takes the size of its seams: a new seam another region builds on is Large, an existing seam is Small. The slicing approval is Medium by rule: the panel red-teams the granularity and the blocking edges, and the tickets are published on its answer. The dependents clause counts tickets that rely on a decision's answer, not the tickets a slicing produces, so it does not fire here. (Owner, 2026-12-04, on approving this spec's own tickets: "this step should also be autonomous".)

**Escalation.** The charter's `escalate` rule (a low-confidence arbiter ruling on a hard-to-reverse decision becomes a human ask) stands unchanged at every caller. Sizing is a second route to the owner, not a replacement for it in this spec.

**Two measurements, no rules.** Two research tickets produce numbers and change no skill text:
- Undeclared decisions: over the diffs of four tickets from past runs, list changes to persisted shape, cross-module interfaces, dependencies and public contracts, and count those with no decision record.
- Checkable objections: rewrite the objections from three past panel or review disputes as claim, check, and the result that would change the answer; count how many could name a check.
Each writes its count and method to `docs/research/` and recommends for or against the rule.

## Testing Decisions

- A good test here fails when the rule's sentence is deleted from the skill and passes when it is present, and reads the skill the way an agent would: by section and step name, not by line number.
- The seam is the existing one, the prose suite over `skills/autopilot/SKILL.md`, the glossary, the README and `docs/`. No new seam.
- One test per rule, each mutation-checked (delete the rule, see the test fail, restore it): the four sizes and their tests; ties size up; `unsizable` is Large; the sizer is not the asker and cites its clause; the stricter of pin and size; the no-charter rule; the debate's round shape, consensus definition and three-round limit; the missing-option brief; dismissed objections are listed; constrained decisions are returned; the `Decisions:` line; the two re-size thresholds; re-size before the next ticket starts; the record line; the report's counts.
- The existing tests for tier order, the no-charter default and the decision-list template change with the rules they pin; none is deleted without a replacement.
- Prior art: the Ask tests added by the `ask-module` spec (tier semantics defined once in Ask, the arbiter defined once with its interface, the glossary matching the skill).
- The restatement list is part of each ticket's report: every sentence in `skills/`, `README.md`, `GLOSSARY.md` and `docs/` that states a tier rule, the no-charter default or the arbiter's callers, each marked edited or standing, and the state of each caller of Ask.
- Glossary entries for decision size, sizer, gate and debate; the Autonomy tier entry lists `debate`.
- Nothing here exists only in a deployed environment.
- What the suite can't show is whether sizes are right. The first run under this spec is the check: the owner reads its size counts and the citations on its Large and Gated decisions.

## Out of Scope

- Folding `--auto-grill` into one unattended mode, the mode × charter table and route flags at launch (architecture-review 05's original body).
- Asking questions up front at launch, the verdict record that earns autonomy, a charter for this repo, design-it-twice for every seam and behavioural obligations in tickets (items 2 and 4 to 7 of the proposed design in architecture-review 05).
- Replacing the arbiter's self-rated confidence with two arbiters on different models.
- A diff-side detector for undeclared decisions and replacing debate rounds with checks. This spec measures both and builds neither.
- Buying reversibility (quoting a seam that makes the losing option a one-ticket swap) in place of escalation.
- Auditing the sizer by blind re-sizing a sample on another model.
- An escalation budget for the owner's attention.
- Any change to build's **Hard stops** or the run guard. Those govern actions; this spec governs decisions.

## Further Notes

- Not shown by either research report: whether multi-round debate converges on the right answer or only on agreement, and whether escalating by reversibility improves outcomes. Both are design bets. The checkable-objections measurement is the first evidence toward the former.
- The debate is modelled on `/adhd`'s isolation rule (branches never see each other) and its deliberate cynics. It does not call `/adhd`, which is a divergent-ideation skill outside the required packs.
- Assumed from the owner's "this makes sense" on 2026-12-04, each correctable in one reply:
  1. A Medium decision with no consensus is built as `returned`, and the two-dependent re-size replaces a numeric cap on `returned` debt. The owner's first wording sent every non-consensus to them.
  2. Charter lines stay as pins and the stricter of pin and size wins, so existing charters keep working.
  3. The sizer runs on the arbiter route as a second role, so no route is added.
- Builds after `.scratch/audit-route/spec.md` only if the two share files at ticket time; `to-tickets` settles the order.

## Comments

- 2026-12-04, tickets written:

> *This was generated by AI during triage.*

Six tickets in `issues/`. Waves: 1 is 01, 05 and 06; 2 is 02; 3 is 03; 4 is 04. Tickets 01 to 04 all edit `SKILL.md` and `tests/test_skills.py`, so they run one at a time. 05 and 06 are read-only research and run beside them. This spec and `.scratch/audit-route/spec.md` edit the same two files, so the two are built one after the other, never in one run's parallel regions.

- 2026-12-04, owner approved the six tickets and added one rule:

> *This was generated by AI during triage.*

The breakdown and waves above are approved. The owner's addition: approving a ticket breakdown is itself a decision the sized process should settle in an unattended plan. It is now the **Plan approvals are sized too** decision, stories 33 and 34, and a criterion on tickets 01 and 03.

- 2026-12-04, launch:

**Run notes · run pocock-orchestration-2026-12-04-1733**
- Route overrides for this run: builder and fixer → `claudeAgent` `claude-sonnet-5-5`, attempt three → `claude-opus-5-5`; triage → `claude-sonnet-5-5`; small read-only tasks → `claude-haiku-5-5`. Reason: the Codex block check was run at launch and failed. With the guard on in a throwaway repo, a fresh `codex exec` session ran a force push without the hook being called; the same command piped to the hook by hand was blocked with exit 2. The hook is registered but Codex has not trusted it.
- Tickets 01 to 04 edit `SKILL.md` and `tests/test_skills.py`: one at a time. 05 and 06 are read-only research and run beside them.
- Quote the spec's decisions in every brief; where a ticket and the spec disagree, the spec wins.
- Each agent runs only the test files its diff touches; the full suite runs once per push. `TMPDIR` stays outside any checkout.
- Public repo: guard or runner findings appear as ID, severity and file:line only.
- `SKILL.md` is live through a symlink on this branch. Work in worktrees; nothing lands on the base except through the merge gate.
- Turn bound 60. Base `autopilot/t3-routing-followups`. Done is this spec merged (no charter).

