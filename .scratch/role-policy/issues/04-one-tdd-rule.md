# 04: One TDD rule for the implementation session

**What to build:** the implementation session builds each behaviour test-first by
following `implement-spec`'s implementer step (`tdd`, red before green) in both
adapters. There is no separate TDD worker on the T3 path.

Blocked by: 02, and owner decision **D2**. If the owner keeps the split, close this
ticket `wontfix` with the reason, and file a follow-up ticket that states the builder
and TDD-worker split once in `## Roles` and applies it to the Claude path too. One
rule in both adapters is the point of this spec.

Status: wontfix

Weight: Lite. It deletes one T3-guide paragraph, amends two ADR paragraphs and drops one seed row.

## Acceptance criteria

- [ ] **The T3 guide's builder and TDD-worker paragraph** becomes "the builder follows `implement-spec`'s implementer step (`tdd`) in its ticket checkout and returns the candidate SHA, base SHA, tests and results".
- [ ] **ADR-0001 ¶2–3** are amended: the implementation session builds each behaviour test-first with `tdd`, and no separate TDD worker is required.
- [ ] **"TDD worker"** is removed from the seed table's builder row in setup and from `## Roles`. The owner's routes file row is left alone; a stale role name there is harmless.
- [ ] **No file in `skills/` or `docs/adr/`** mentions a TDD worker, and `python3 -m pytest -q` is green.

## Comments

- 2026-12-03: owner accepted every recommended decision (A–P in the planning thread); this ticket waits only on its `Blocked by:` tickets now.
- 2026-12-03: owner reversed D2 (decision C): keep the separate TDD worker, preferably on a different harness from the builder. Closed `wontfix`; ticket 05 states the split once and routes it. Pocock's `tdd` bans writing all tests first ("horizontal slicing"), so the split stays one behaviour at a time, as ADR-0001 ¶2–3 already says.
