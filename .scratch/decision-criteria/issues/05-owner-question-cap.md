# 05: A plan that needs more than five owner answers stops and re-scopes

Status: resolved via PR #25
Blocked by: 04
Weight: Lite. One rule in plan's **End**.
Decisions: None

## Parent

`.scratch/decision-criteria/spec.md`

## What to build

Under `plan --auto`, when a sixth `human` entry would be posted, the plan ends with its list and one more entry recommending a re-scope at product level. Returned entries and hard stops don't count. The spec's **The owner-question cap** decision is the contract; quote it.

## Acceptance criteria

- [ ] Plan's **End** states the cap as the spec words it.
- [ ] One test, shown red first.
- [ ] The report carries the restatement list.
- [ ] `tests/test_skills.py` is green.
