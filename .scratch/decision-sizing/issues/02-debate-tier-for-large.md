# 02: A Large decision gets a debate, and only a failed debate reaches the owner

Status: resolved via PR #23 (squash `e605be5` on `autopilot/t3-routing-followups`, 2026-12-04)
Blocked by: 01
Weight: Standard. It adds an Autonomy tier and decides when a Large decision is accepted without the owner.

## Parent

`.scratch/decision-sizing/spec.md`

## What to build

A Large decision goes through the `debate` tier. A debate that reaches consensus is accepted and built without waiting; one that does not after three rounds goes on the owner's decision list with the surviving objection quoted. A Gated decision reaches the owner with a recommendation the panel has already red-teamed. The spec's **The debate (Large)** and **Constrained decisions** decisions are the contract; quote them in the brief.

## Acceptance criteria

- [ ] Ask defines the `debate` tier, and Large selects it. The tier order used for "stricter" is human, debate, returned, panel, agent.
- [ ] One round is two fresh red teams on the heavy-review route, each briefed as a cynic, plus the arbiter. Each gets the charter when there is one, the question, the options with the recommended one marked and the evidence, and not the asker's reasoning.
- [ ] One cynic per round is also briefed to name an option missing from the list.
- [ ] Each cynic reports only objections that would change the answer. The arbiter rules each one upheld or dismissed with a one-line reason; the asker never dismisses.
- [ ] Consensus is a round in which no objection is upheld. An upheld objection revises the recommendation and starts the next round with fresh cynics, who get the revised recommendation and the upheld objections.
- [ ] After the third round without consensus the question follows the `human` tier, and its entry quotes the surviving objection.
- [ ] The record of a debated decision lists every dismissed objection with its reason.
- [ ] The arbiter's ruling on a Large or Medium decision lists the other decisions its answer constrains, and each is sized with that dependency counted.
- [ ] A Gated question's entry carries a recommendation prepared by the Medium-size panel.
- [ ] The charter template gains a `debate` line, empty by default, and `GLOSSARY.md` defines debate and lists it under Autonomy tier.
- [ ] Ask states the cost: at most nine delegates for one Large decision.
- [ ] One `tests/test_skills.py` test per rule above, each mutation-checked.
- [ ] The report carries the restatement list, including every sentence that lists the tiers, and the state of each caller of Ask and of the arbiter.
- [ ] `tests/test_skills.py` is green.
