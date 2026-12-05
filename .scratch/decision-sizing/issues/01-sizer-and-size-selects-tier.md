# 01: A sizer sizes every unattended ask, and the size selects the tier

Status: resolved via PR #23 (squash `e605be5` on `autopilot/t3-routing-followups`, 2026-12-04)
Blocked by: None (can start immediately)
Weight: Standard. It changes who answers for the owner in every unattended session.

## Parent

`.scratch/decision-sizing/spec.md`

## What to build

Before Ask picks an Autonomy tier for an unattended question, a sizer sizes the decision and the size selects the tier. After this ticket a run records, on every decision it makes for the owner, its size, the test that fired and what that test cites. Large maps to `human` until ticket 02 adds the debate. The spec's size table and its **Size selects the tier**, **Charter lines are pins**, **The sizer** and **The record** decisions are the contract; quote them in the brief.

## Acceptance criteria

- [ ] Ask defines the four sizes with the spec's tests, word for word where the spec gives a list (the six gates; persisted data shape, a seam another region builds on, three or more dependents; one named seam and one ticket's redo; naming, file layout, a library already in the stack).
- [ ] Sizing runs first for every unattended ask. Gated selects `human`, Medium `panel`, Small `agent`, and Large `human` with a note that ticket 02 replaces it.
- [ ] The sizer is a fresh delegate on the arbiter route with its own brief. It gets the question, the options and the tickets and decisions that cite the question, never the asker's reasoning or a suggested size. It returns one size, the clause that fired and the file, ticket or decision that satisfies it.
- [ ] Where two clauses fire the larger size wins, and a question no clause can be checked for returns `unsizable`, treated as Large.
- [ ] A charter Autonomy line still matches by topic; the effective tier is the stricter of the line's tier and the size's tier.
- [ ] Wherever Ask records an answer it adds `size: <size> (<clause>; <citation>)`, and the decision-list entry template carries the same line.
- [ ] `to-spec`'s seam check and `to-tickets`' slicing approval are sized like any other unattended ask (the spec's **Plan approvals are sized too**): the seam check takes the size of its seams, the slicing approval is Medium by rule, and neither goes to the owner by default. `plan --auto`'s sentence listing what goes through Ask is edited or marked standing.
- [ ] ADR-0003 stands: the arbiter's interface is unchanged, and the sizer is described as a second role on its route.
- [ ] `GLOSSARY.md` defines decision size, sizer and gate.
- [ ] One `tests/test_skills.py` test per rule above, each mutation-checked (rule deleted, test fails, rule restored).
- [ ] The report carries the restatement list: every sentence in `skills/`, `README.md`, `GLOSSARY.md` and `docs/` that states tier selection, each marked edited or standing, and the state of each caller of Ask.
- [ ] `tests/test_skills.py` is green.
