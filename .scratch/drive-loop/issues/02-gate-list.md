# 02 — The gate list: every check has evidence, a miss and a route

**What to build:** the per-ticket Drive checks rewritten as one gate list
shaped like arch mode's gates. Each gate names its runner (driver or fresh
agent), its evidence, what a miss is, and the outcome-table row the miss routes
to. One attempt rule sits over the whole list. This ticket covers today's checks
only; Prove, scrap and security are ticket 05.

## Parent

`.scratch/drive-loop/spec.md`

## Notes for the implementer

- Today's checks and their missing fail paths:
  - the driver's suite and typecheck re-run: red has no route;
  - acceptance boxes: no route;
  - `code-review`: "Review-clean" is used in the skill but defined only in queue
    mode's completion criterion;
  - map mode's gather evidence: no route, and it is unstated whether review
    applies to a `research/<name>` branch.
- Arch mode's gates are the **template**, not adapters of this list. They judge
  a candidate, not a diff, and they stay in arch mode.
- Say whether a repaired commit gets a fresh review. The per-ticket ceiling in
  the delegation budget (4 plus one repair) must stay arithmetic someone can
  check.
- Modes **contribute gates**; they do not restate the loop. Queue mode
  contributes acceptance boxes. Map mode contributes gather evidence.
- Record each gate's verdict on the ticket, so that a resumed run does not redo
  settled gates.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] Drive's checking steps are one gate list; each gate has runner, evidence, miss and route
- [ ] Every route names a row in ticket 01's outcome table
- [ ] "Review-clean" is defined once, in the gate list
- [ ] Queue and map mode contribute gates and do not restate the loop
- [ ] It is stated whether a repair gets a fresh review, and the budget arithmetic matches
- [ ] Gate verdicts are recorded on the ticket
- [ ] Full suite green
