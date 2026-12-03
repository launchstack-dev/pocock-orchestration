# 04: The arbiter is one interface with six callers

Status: resolved (merged to integration)
Blocked by: 01
Weight: Standard. It redefines a glossary term and the arbiter's input and output at six call sites. No money, auth or data model.

## Parent

`.scratch/ask-module/spec.md`

## What to build

"The arbiter" means one thing everywhere.

- **Ask defines it once.** A fresh agent (Models: the arbiter) gets the question, the options with the recommended one marked, and the evidence, but not the asker's reasoning. It returns one option, a one-line reason, and high or low confidence. A low-confidence ruling on a hard-to-reverse decision becomes a human ask, which is the charter's `escalate` line, applied at every caller.
- **Each caller names its options and evidence in one clause:**
  - the panel tier;
  - `--auto-grill` approval;
  - grilling's closing confirmation;
  - build's failed check: continue, park, scrap, keeping the 5-fixer cap and the scrap rule; park posts an entry;
  - T3.md:5 and :62 disputed findings: uphold or dismiss;
  - run step 6's disputed acceptance check: holds or red.
- **Update GLOSSARY.md's Arbiter definition,** and add Ask, Attended/Unattended, Autonomy tier and Decision list (wording in the spec's proposals).
- **Add `docs/adr/0002-the-arbiter-is-one-interface.md`** from the spec's draft.

## Acceptance criteria

- [ ] The arbiter's bold definition appears once in SKILL.md. Build, plan and run each name the arbiter at their call sites. T3.md's two dispute lines name the arbiter with uphold/dismiss.
- [ ] Build's arbiter keeps continue/park/scrap, the 5-fixer cap and the scrap rule.
- [ ] GLOSSARY.md's Arbiter entry matches the interface. ADR-0002 exists and doesn't contradict ADR-0001.
- [ ] The Models table is untouched. If candidate 1 has landed, its arbiter row is checked to still cover every caller.
- [ ] New test: one arbiter definition, and the build, plan and run sections each mention the arbiter. `python3 -m pytest -q` passes.

## Comments

- 2026-12-03 orchestrator: `## Models` became `## Roles` (role-policy) before this was built, so the "Models table untouched" check reads "the Roles seed row's arbiter route covers every caller" (it does: Planner, heavy-review, arbiter). ADR-0002 was taken, so the ADR is `docs/adr/0003-the-arbiter-is-one-interface.md`.
- 2026-12-03 orchestrator (PR #11 round 2): T3.md now states disputed-finding routing once (line 63, uphold or dismiss); the duplicate at line 5 was removed in round 1, so "two dispute lines" reads as one.
