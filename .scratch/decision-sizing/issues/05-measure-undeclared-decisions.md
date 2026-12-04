# 05: Measure how many decisions past runs made without declaring them

Status: resolved via PR #23 (squash `e605be5` on `autopilot/t3-routing-followups`, 2026-12-04)
Blocked by: None (can start immediately)
Weight: Lite. Read-only research with one written result; it changes no skill text.

## Parent

`.scratch/decision-sizing/spec.md`

## What to build

A number the owner can use to decide whether a detector for undeclared decisions is worth a rule. Sizing only governs decisions someone raises; this measures how many were never raised.

## Acceptance criteria

- [ ] Four merged tickets from past runs are chosen and named, with the reason each was picked; at least two come from a run that built product code, not skill prose.
- [ ] For each ticket's diff, every change to persisted data shape, a cross-module interface, a dependency or a public contract is listed.
- [ ] Each listed change is matched to a decision record (an ADR, a decision-list entry, a recorded assumption) or marked undeclared.
- [ ] The result, written under `docs/research/`, gives the count declared and undeclared, the method, and what the method could not see (implicit contracts such as a payload shape or an ordering assumption).
- [ ] It ends with one recommendation, for or against a detector rule, with one line of reasoning.
- [ ] No file under `skills/` changes.
