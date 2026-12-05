# 02: A disputed ruling cites a check someone else ran

Status: resolved via PR #25
Blocked by: 01
Weight: Standard. It changes what an arbiter ruling must rest on.
Decisions: None

## Parent

`.scratch/decision-criteria/spec.md`

## What to build

A ruling on a disputed finding, a disputed test or an objection cites the check it rests on, run by an agent other than the claimant. With no check possible, a disputed review finding is upheld and a decision follows its size. The arbiter's confidence is high only when its check settles the question as worded. The spec's **The check rule** decision is the contract; quote it. This is the one change to Ask the freeze allows.

## Acceptance criteria

- [ ] Ask's arbiter paragraph carries the check rule and the confidence definition in at most four sentences.
- [ ] The `escalate` rule is unchanged and reads the new confidence.
- [ ] One test per rule, each shown red first.
- [ ] The report carries the restatement list for the arbiter's confidence and the state of each caller of the arbiter.
- [ ] `tests/test_skills.py` is green.
