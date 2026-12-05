# 04: Routing block and own-rules list name the audit

**What to build:** in a repo set up (or re-set up) with autopilot, the `## Skill routing`
block gives the ponytail audit its own owner beside Pocock `code-review`, so "review my
PR" and "audit this repo" each have one owner:

- "Code review → code-review" gains "· quality audit (bugs, security, load, lean) → ponytail-audit / ponytail-review, or `/autopilot audit` for two models".
- The two-model audit joins autopilot's own-rules list in SKILL.md's opening sentence, in CLAUDE.md's "Working in this repo" bullet and in README's opening, which links to the skill's list rather than restating a count.

Weight: Lite. Three one-line edits plus the routing template line.

Blocked by: 01; owner decision D2. If ask-module 05 (own-rules list) is in flight, rebase onto it: both edit the same sentence.

Status: ready-for-agent

- [ ] The routing block template in setup has the quality-audit owner on the code-review line. The existing routing tests still pass (heading first, marker, "Not used here" line).
- [ ] The own-rules list names the audit in all three places.
- [ ] This repo's own CLAUDE.md routing block is updated to match.
- [ ] `python3 -m pytest -q` green.

## Comments

- 2026-12-03: owner accepted every recommended decision (A–P in the planning thread); this ticket waits only on its `Blocked by:` tickets now.
