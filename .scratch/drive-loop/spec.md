# Spec — The Drive loop: one verdict module, one outcome table, one routing table

Status: wontfix

Source: `/improve-codebase-architecture` run of 2026-11-02, candidates **1**, **3**,
**4** and **6** (report archived at
`$TMPDIR/architecture-review-20261102-132840.html`), plus the review of the
"Autopilot skill stack: gstack + Matt Pocock + pstack" doc the same day.
Candidate 2 (Race) is the `race` spec and depends on this one. Candidate 5 is
appended to `tracker-depth`.

## Problem Statement

The user wants autopilot's results to be trustworthy: a ticket should advance
only on evidence, and every failure should go somewhere defined. They also want
to add three checks borrowed from pstack and gstack: runtime proof from the
running app, a scrap rule that sends a ticket back to design, and a security
review.

Today the protocol cannot take those additions cleanly:

- **What counts as proof, what a check returns, and where a miss goes are spread
  over five places**: Step 3.3 (the driver re-runs the suite), Step 3.5
  ("Review-clean"), queue mode's completion criterion (the only place
  "Review-clean" is defined), map mode's gather criterion, and the circuit
  breakers. Several misses route nowhere: a red re-run, an unticked acceptance
  box, a gather ticket with no evidence. Three new checks would land in four
  more places.
- **Lanes, breakers and escalation are restated per mode and have drifted.**
  The breakers say "Halt the run" but two of the five do not halt. The
  escalation list exists in four versions (seven classes, three, one, six).
  Queue mode calls a park a Decide. "Landed" names both an open-ticket status
  and a report bucket meaning closed. Go-ahead has no path after the user says
  yes, so a security check on an auth ticket has nothing to run on.
- **Nothing says which skill does which job.** Three skill lists disagree;
  gstack's `review`, `verify`, `spec` and `investigate` sit in the same
  directory as Pocock's `code-review`, `to-spec` and `diagnosing-bugs`; and the
  behaviour that matters to an unattended driver (does it spawn agents, ask the
  user, edit code?) is written nowhere. That is how the brief line came to
  forbid the reviewer's own `code-review` call (fixed by hand in `e149acc`).
- **The local close write is never named.** Arch-mode #1 landed on 2026-09-19 and
  stayed `Status: claimed` for six weeks, blocking #2 and #3, because the
  protocol never says what a local close writes.
- **Two of six briefs are never written down**: the reviewer brief (the one that
  must pass the spec path, or `code-review` asks the user) and the repair brief.

## Solution

Three tables in the skill, each the single owner of its rule, plus the briefs
that point at them.

1. **The verdict module (gate list).** The per-ticket checks become a list
   shaped like arch mode's gates. Each gate states who runs it (driver or a
   fresh agent), what counts as evidence, what a miss is, and the outcome a miss
   routes to. One attempt rule, covering every miss that routes to repair, and the scrap rule sit over the whole list. Modes
   contribute gates; they do not restate the loop. Prove, scrap and security are
   rows, not new steps.
2. **The outcome table.** Every outcome (advance, repair, park, decide,
   go-ahead, halt, skip) states its tracker write on GitHub and locally, its
   report bucket, and whether it ends the ticket or the run. The breakers split
   into per-ticket rules and run halts. There is one escalation list, and every
   other document points at it. Go-ahead gains a drive-after-yes path.
3. **The routing table.** For each job (implement, review, prove, security,
   research, prototype, debug, plan review, hand-over), it names the owning
   skill and pack, invoke vs read-and-cut, which steps are cut, and its
   behaviour facts (spawns agents and how many, asks the user, edits code),
   with the driver's adaptation beside each. Mode documents name jobs, not
   skills.
4. **The briefs.** A shared core (evidence supremacy, the budget line, the
   evidence demand) is stated once. Each brief lists only its additions, and the
   reviewer and repair briefs get written.

## User Stories

1. As the user, I want a ticket to advance only on evidence I could re-check, so that "green" means the same thing on every ticket.
2. As the user, I want every gate miss to route to a named outcome, so that a red re-run never leaves a ticket in an undefined state.
3. As the user, I want the driver's own suite re-run to be a gate with a stated miss, so that a subagent claiming success over a red suite is caught and routed.
4. As the user, I want unticked acceptance boxes to be a gate miss, so that a ticket cannot close with its own criteria unmet.
5. As the user, I want "review-clean" defined once, in the gate list, so that map mode and queue mode mean the same thing by it.
6. As the user, I want map gather tickets to have a gate with a miss path, so that a research ticket with no evidence parks instead of resolving.
7. As the user, I want a Prove gate that collects runtime evidence from the running app when the repo has a verification skill, so that tests passing is not the only proof.
8. As the user, I want the Prove gate to report "skipped: no verification skill" when there is none, so that an unexercised gate never reads as a passed one.
9. As the user, I want Prove never to use a skill that edits code, so that the prover never repairs what it is judging.
10. As the user, I want a baseline Prove run before the first ticket when the repo has a verification skill, so that a broken app is not blamed on the first ticket, the way a red suite before starting already halts the run.
11. As the user, I want a scrap rule (two departures of the same kind from the design, or type casts needed to compile), so that a ticket fighting its design goes back to design instead of to a third attempt.
12. As the user, I want a scrapped ticket to land in Decide with the departures as evidence, so that I settle the design question in the batch.
13. As the user, I want the reviewer to report scrap-rule evidence (casts, repeated workarounds) from the diff, so that the rule is checked by someone other than the author.
14. As the user, I want a security gate running `/cso` on tickets touching auth, payments, secrets or tenancy, so that risky diffs get a specialist review.
15. As the user, I want Go-ahead tickets to be drivable after my explicit yes, so that approval leads to work rather than a dead end.
16. As the user, I want a Go-ahead ticket driven after my yes to pass the security gate before it closes, so that approval of intent is not approval of an unreviewed diff.
17. As the user, I want one attempt rule over every gate miss that routes to repair (two attempts, then park), so that repair counting does not differ per gate.
18. As the user, I want it stated whether a repaired commit gets a fresh review, so that the per-ticket agent ceiling is arithmetic I can check.
19. As the user, I want one outcome table naming each outcome's tracker write, so that a close on a local tracker always writes `Status: resolved` and a ticket like arch-mode #1 cannot stay claimed after landing.
20. As the user, I want each outcome to name its report bucket, so that Parked, Decide and Go-ahead never blur.
21. As the user, I want the breakers split into per-ticket rules and run halts, so that "halt" always means the run stops.
22. As the user, I want the status "Landed" (open, commit names it) and the report bucket for closed work to have different names, so that one word does not mean two states.
23. As the user, I want one escalation list that every mode and the README point to, so that no reader takes a shorter copy as the whole rule.
24. As the user, I want the map's own Notes to stay binding as a source of escalation, so that repo policy still governs.
25. As the user, I want one routing table naming the owning skill per job, so that gstack and Pocock skills never compete for the same job inside a run.
26. As the user, I want each routed skill's behaviour facts recorded (spawns agents, asks the user, edits code), so that the driver budgets and briefs around them.
27. As the user, I want `code-review`'s two agents counted in the budget, so that the 15-agent ceiling is true.
28. As the user, I want the reviewer brief to pass the spec path and the fixed point, so that `code-review` never stops to ask me where the spec is.
29. As the user, I want mode documents to name jobs rather than skills, so that swapping a pack is a one-table edit.
30. As the user, I want the invoke-vs-read rule derived from each skill's own frontmatter, so that skill lists cannot disagree again.
31. As the user, I want the shared brief core stated once, so that a brief cannot silently omit evidence supremacy.
32. As the user, I want a written repair brief, so that the repair agent knows it amends the commit and what evidence to return.
33. As the user, I want arch mode's gate misses to route through the same outcome table, so that its Decide and Go-ahead mean what the ticket loop means.
34. As the user, I want the end-of-run report's buckets to come from the outcome table, so that the report and the tracker writes cannot disagree.
35. As a later autopilot run, I want gate verdicts recorded on the ticket, so that a resumed run does not redo settled gates.
36. As the user, I want the README to carry the headline claims and point to the tables, so that the human-facing summary cannot drift from the rules.

## Implementation Decisions

Decisions the user approved on 2026-11-02 are marked **(approved)**.

- **The verdict module is a gate list in the Drive section.** A gate is a row
  with: name, runner (driver / fresh agent / skip), evidence, miss, routes to
  (an outcome-table row). Order: suite + typecheck (driver) → acceptance boxes
  (driver) → Prove (driver, or one fresh agent if the skill spawns agents; conditional) → review (fresh agent,
  `code-review`) → security (fresh agent, conditional). The review gate also
  reports scrap-rule evidence.
- **Arch mode's gates are the template, not adapters of this list.** They judge
  a candidate, not a diff, and stay in arch mode. They route through the shared
  outcome table.
- **Modes contribute gates, not loops.** Queue mode contributes acceptance boxes.
  Map mode contributes the gather-evidence gate, and states whether review
  applies to a `research/<name>` branch.
- **Prove is conditional (approved).** It runs only when the repo has a
  verification skill. Otherwise the gate's verdict is `skipped: no verification
  skill`, reported as such. gstack `verify` is never routed to Prove, because it
  edits code. A Prove baseline joins the red-suite-before-start halt.
- **The scrap rule** is two departures of the same kind from the design, or type
  casts needed to compile. It routes to Decide, not repair, and it sits beside
  the existing two-attempts rule, which it does not replace.
- **Go-ahead gains drive-after-yes (approved).** An explicit per-item yes moves
  the ticket into Drive with the security gate mandatory. It is still never
  autonomous.
- **The outcome table** rows: advance, repair, park, decide, go-ahead, halt,
  skip. Columns: GitHub write, local write, report bucket, ends (ticket / run /
  nothing). The local close write is `Status: resolved`. The `autopilot` label
  or `(autopilot)` marker is removed on every row that ends the ticket.
- **Breakers split.** Per-ticket: two attempts → park; scrap → decide; claimed
  out from under you → skip. Run halts: three consecutive parks, the agent
  ceiling, a red baseline.
- **The status "Landed" keeps its name**, because `bin/frontier` emits it and the
  JSON is frozen. The report bucket is renamed **Closed**.
- **Budget (approved).** `code-review`'s two agents count. The ceilings
  are per-ticket 5, or 6–7 when a gate runs its own agent (approved 2026-11-02, ticket 05) — and a run ceiling that rises to 15 (three tickets at 5; approved 2026-11-02). This spec makes the routing table its source.
- **The routing table lives in the skill's Step 0.** The owner per job:
  implement → `implement` (read, last two steps cut) with `tdd`; review →
  `code-review`; prove → the repo's `verify-<app>` skill, else skip; security →
  `/cso`; research → `research`; prototype → `prototype`; debug →
  `diagnosing-bugs`; hand-over → `triage`'s agent brief. Plan review is reserved
  for the `plan-mode` spec. gstack `review`, `investigate`, `spec` and `verify`
  are never routed inside a run.
- **Invoke vs read is derived** from the skill's `disable-model-invocation`
  frontmatter, not listed.
- **The brief core** is evidence supremacy, the budget line and the evidence
  demand. The reviewer brief adds the fixed point, the spec path and the scrap
  check. The repair brief adds the review findings and the amend instruction.

## Testing Decisions

The modules are prose the model executes, so most of this work has no unit
seam. Proposed seams, highest first:

- **Seam 1 — the dogfood run (primary).** This spec's own tickets after the
  first are driven by autopilot through the new gate list. Each later ticket's
  park, close or Decide is the observed behaviour, recorded on the ticket.
  Prior art: arch-mode #03's "record the run itself".
- **Seam 2 — a doc-consistency test (one new pytest module).** It reads the
  skill's markdown and asserts:
  - every skill named in the routing table exists in the resolved skills
    directory;
  - its invoke/read classification matches its frontmatter;
  - every gate's "routes to" names an outcome-table row;
  - no mode document contains its own escalation list.

  This catches exactly the drift this spec fixes. Prior art: the existing
  suite's style of pinning behaviour that already regressed.
- **Not tested:** whether the model obeys the tables. Seam 1 observes that; no
  test can.
- A good test here asserts on what a reader sees in the documents, never on
  wording or section order.

## Out of Scope

- Race (parallel attempts): the `race` spec, blocked on this one.
- Plan mode (idea → plan review → spec → tickets): the `plan-mode` spec, after
  this one.
- `--scan` seeing local trackers: `tracker-depth`, new ticket after #4.
- Vendoring, pinning and update jobs for the skill packs (`agent-stack`).
- Any change to `bin/frontier` behaviour, statuses, JSON keys or exit codes.
- Creating a verification skill for any app.

## Further Notes

- This spec is autopilot rewriting its own instructions. Work happens in the
  `autopilot/drive-loop` worktree, so the live symlinked skill is untouched
  until merge.
- The first ticket (the tables) cannot be driven by the loop it creates. Drive it
  under the current loop. Later tickets run under the new one, and that is the
  dogfood.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Comments

- 2026-12-03, triage:
  > *This was generated by AI during triage.*

  wontfix (superseded): this targets the previous engine (`bin/frontier`, QUEUE-MODE, `--arch`, the Drive loop), which commit 4b43dfc deleted when autopilot became a thin sequencer. Nothing here was rejected; the code it describes no longer exists.
