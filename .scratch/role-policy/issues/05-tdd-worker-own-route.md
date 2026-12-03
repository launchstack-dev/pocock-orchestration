# 05: The TDD worker is its own role, on a different harness from the builder

**What to build:** the builder and TDD-worker split from ADR-0001 is stated once, in the role policy (`## Roles` after ticket 01), and both adapters follow it. For each agreed behaviour, the TDD worker writes one failing test at the ticket's seams and shows the expected failure; the builder then makes it pass and verifies green; repeat. That keeps Pocock `tdd`'s vertical slices (one test, one implementation), split across two sessions so the person writing a test never wrote the code it checks. The TDD worker gets its own route, which by default runs on a different harness from the builder.

Blocked by: 02
Status: resolved (PR #9, 8c4ef72)

Weight: Standard. It changes who writes tests on every ticket in both adapters, and the owner's routes.

## Acceptance criteria

- [ ] `## Roles` lists **TDD worker** as its own role with the per-behaviour handoff above, citing ADR-0001 ¶2–3 instead of restating them.
- [ ] The builder may not edit a test the TDD worker wrote. If it thinks one is wrong, it says so in its report and the arbiter rules; the independent review checks the builder's diff leaves those tests unchanged.
- [ ] Claude adapter: the TDD worker runs as a fresh native subagent (or `claude -p`) on its own route, so the split exists outside T3 too.
- [ ] T3 adapter: T3.md's builder paragraph points at `## Roles` instead of carrying its own copy.
- [ ] The setup seed table gives TDD worker its own row, defaulting to a different harness from the builder (with Codex builders, a Claude model) and with the builder's route as the availability fallback. Setup shows that default and asks the owner before writing it; it never edits an existing routes file.
- [ ] `python3 -m pytest -q` is green, with a consistency test that the role policy names TDD worker and that SKILL.md and T3.md describe the split in only one place.

## Comments

- 2026-12-03: filed by the orchestrator after the owner kept the split (see ticket 04).

- 2026-12-03: Centralized the TDD handoff and test ownership in Roles, wired both adapters to it, and seeded separate primary harnesses.
