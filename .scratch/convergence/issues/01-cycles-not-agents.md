# 01 — Convergence cycles replace the agent budget

**What to build:** remove the agent-count budget and put a per-ticket convergence loop in its place. Approved by the user on 2026-11-02, who said: "the agent count block is stupid … convergence loop cycle count … 5 cycles default limit".

## Decisions (approved, not to be reopened)

- **Delete the agent budget.** This covers the base of 4, the per-ticket ceiling of 5/6/7, the run ceiling of 15, the run-start check "total plus that ticket's ceiling ≤ 15", the "Run ceiling" breaker, the running agent count in the report, and the tests that pin those figures. "Serial, one agent in flight" stays: one ticket's agents run one at a time.
- **Keep the brief line** ("Perform this work directly. Do not spawn additional agents…") and its named exceptions, `code-review` and `cso`. The brief line is what stops runaway spawning.
- **A cycle** is one repair followed by a **fresh** review, a new reviewer agent each time, on the reviewer brief. The driver's "Repair re-check" (trace instead of re-review) goes away. Suite, the mode's gate and Prove re-run after each repair, before the fresh review.
- **The convergence rule.** A ticket keeps cycling only while each review returns strictly fewer hard findings than the one before it, and no hard finding from an earlier review comes back. When the count stalls or rises, or a finding recurs, there is no new information, so the ticket goes to **park**, with the findings history as evidence.
- **The cycle cap.** The default is **5 cycles** per ticket. Reaching the cap → **park**. `/autopilot --cycles N` overrides it for one run (N ≥ 1). The report states the cap in force whenever it isn't the default.
- **Misses before Review** (red Suite, mode's gate, Prove) are cycles too. A repair is dispatched, and it counts toward the same cap and the same convergence history. The convergence count for a pre-review miss is its failing checks.
- **The verdict record** carries the cycle number and each review's hard-finding list, replacing `repair: spent`, so a resumed run continues the count instead of restarting it.
- **Unchanged:** scrap → decide; Security's miss → decide, never repaired; the Frontier gate; the "three consecutive parks" and "red baseline" run halts; the held-branch decide.

## Acceptance

- [x] No agent-count ceiling, ledger or run-start check remains in `skills/` or `README.md`; the brief line remains
- [x] Each repair is followed by a fresh review; the Repair re-check gate is gone
- [x] The convergence rule and the 5-cycle default are stated once, in **The gates**, with `--cycles N` in the frontmatter `argument-hint` and in the README
- [x] The verdict record carries cycles and finding lists; Resuming continues the count
- [x] Outcomes, the breakers and the per-ticket rules route a non-converging or capped ticket to **park**
- [x] Tests: the budget-figures test is replaced by one that checks the cap and the convergence rule appear consistently, shown failing once
- [x] Full suite green, ruff clean

**Blocked by:** none

**Status:** resolved

## Comments

autopilot verdicts (2026-11-02). This ticket was driven under the rule it introduces:
- **Frontier:** pass. **Suite:** pass at 210, ruff clean. **Prove:** `skipped: no verification skill`. **Acceptance boxes:** pass, 7/7.
- **cycle 0, Review** against `e7ec256`: miss, **2 hard**:
  - (a) a fresh reviewer never re-checks earlier findings;
  - (b) Prove's route names the deleted budget.
  - Incident: a `code-review` axis agent ran `git checkout` in the repo and returned on its own. The brief now forbids moving HEAD.
- **cycle 1, Review** against `79ac870`: (a) and (b) confirmed fixed. Miss, **1 hard**:
  - (c) after a switch between gates, the reviewer gets only the previous miss's list. Fewer than 2 with no recurrence, so the ticket kept cycling.
- **cycle 2, Review** against `b18cc5d`: (c) confirmed fixed. Miss, **2 hard**:
  - (d) on GitHub, a ticket whose commit already exists comes back as LANDED on resume ("close it?") instead of continuing its cycles. Cause: `bin/frontier` ranks LANDED above CLAIMED. Reproduced against a copy of `frontier`.
  - (e) a run that dies between a miss and its repair re-runs the gate on resume, finds the carried findings unfixed, and parks with no repair spent.
- **Outcome: park.** The count rose from 1 to 2, so the cycle rule stops the ticket.

**Why parked, and what it needs:** (d) and (e) are both about resuming. (d) needs a `bin/frontier` change: an `autopilot`-marked ticket whose verdict record ends in a miss should read as CLAIMED, not LANDED. That change is outside this ticket's files. It is better as its own ticket than as cycle 3 here.

User decision (2026-11-02): **merge as-is**. Per-gate counting is signed off. Findings (d) and (e) move to ticket 02.
