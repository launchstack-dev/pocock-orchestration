# 05 — New gates: Prove, the scrap rule, and security after a yes

**What to build:** three new rows in ticket 02's gate list. Prove gives runtime
evidence from the running app. The scrap rule sends a ticket back to design. The
security gate runs on Go-ahead tickets driven after the user's yes.

## Parent

`.scratch/drive-loop/spec.md`

## Notes for the implementer

- **Prove (approved, conditional).** It runs only when the repo has a
  verification skill. Otherwise its verdict is `skipped: no verification
  skill`, reported as such and never read as a pass. It never uses a skill that
  edits code. When the repo has a verification skill, a baseline Prove run joins
  the red-suite-before-start halt.
- **Scrap rule.** Two departures of the same kind from the design, or type casts
  needed to compile, route to Decide with the departures as evidence. It sits
  beside the two-attempts rule and does not replace it. The reviewer reports the
  evidence, since the author cannot judge it.
- **Security (approved).** `cso` runs as a mandatory gate on tickets driven
  through Go-ahead's after-yes row. It is never autonomous: the yes is per item.
- Each gate needs a routing-table row from ticket 03 and a brief addition from
  ticket 04.

**Blocked by:** 02, 04

**Status:** ready-for-agent

- [ ] Prove is a gate row with its skip verdict and its baseline
- [ ] The scrap rule is a gate row routing to Decide
- [ ] Security is a gate row bound to Go-ahead's after-yes path
- [ ] Each new gate has a routing-table row and the consistency test covers it
- [ ] Full suite green
