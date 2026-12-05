# 03: Fold `--effort` into ticket weight (pending owner D1)

Status: resolved

Blocked by: 02

Weight: Lite. Deletes a flag and a table and moves one definition; behaviour gets stricter (Lite keeps the merge gate). Waits on decision D1, which removes an owner-facing flag.

## Parent

`.scratch/named-steps/spec.md` (Decision list, D1)

**What to build:** one input for how much process a ticket gets. `--effort` leaves the skill's argument hint and README. `## Effort` is replaced by `## Ticket weight`, which says:

- what Lite, Standard and Heavy mean (Lite: a bounded change with clear acceptance criteria; Heavy: money, auth or the data model; Standard: the rest);
- that weight is recorded on each ready ticket with a one-line reason;
- that Heavy adds DESIGN-IT-TWICE in plan's **Architecture** and `/pstack:interrogate` in build's **Independent review**;
- that Lite and Standard run the same build and the same merge gate.

Plan's **Spec and slice** cites the section instead of defining Heavy. In the T3 guide, the weighting paragraph cites `## Ticket weight` for the meaning, keeps who assesses weight and the review-route rule, and loses "under the existing effort table"; the `ticket-weighting` stage reads "Assign ticket weight with evidence". Add the flags check (spec, check 5): the argument hint's flags equal README's documented flags. Fix README's "Two options" lead-in, which counts five.

**If D1 comes back ✗:** keep the flag as a run-level floor, rewrite the Lite row by step name so it keeps the independent review, and still add the flags check.

- [ ] D1 is answered on the decision list. Move this ticket to `ready-for-agent` only then.
- [ ] `grep -rn -- '--effort\|effort table'` over the skill, the T3 guide and README returns nothing (D1 ✓).
- [ ] Weight is defined in one place; the T3 guide and plan cite it.
- [ ] The flags check is green, and it turns red when `--effort` is put back in only the argument hint (mutation; restore from a scratchpad backup).
- [ ] `python3 -m pytest -q` is green.

## Comments

- 2026-12-03: owner accepted every recommended decision (A–P in the planning thread); this ticket waits only on its `Blocked by:` tickets now.
- 2026-12-03 (Codex) — Recorded ticket weight replaces `--effort`, with the same build and merge gate for Lite and Standard. README documents unattended `plan --auto` and its charter requirement, so its options match the skill's argument hint.
- 2026-12-03: merged in PR #7 (squash 255b3ea on autopilot/t3-routing-followups) after a clean independent recheck at 57da10a.
