# 12 — Finish the presence-over-truth sweep

**What to build:** ticket #06 fixed `if args.map:` but the same shape survives
two lines away, in the argument handling. One of them fails **open**, which is
the direction `CLAUDE.md` says every regression so far has taken.

- **`use_local = bool(args.local)`** — `--local ""` is presence, not truth: the
  user asked for the local tracker and silently gets GitHub mode instead.
  Reading the wrong tracker is the fail-open case.
- **`if args.roots`** — `--roots ""` silently scans `~/Projects` rather than
  erroring on an empty root list.
- **`if not kids:` in `map_children`** — an API that authoritatively returns no
  children for a childless map is indistinguishable from an API failure, so a
  genuinely childless map gets body-inferred children instead of an empty
  frontier. Decide whether that fallback should be reached only on a raised
  `TrackerError` rather than on an empty result.

Neither empty string is a legitimate value, so the first two are about failing
loudly rather than about supporting them.

For consistency while there: `landed = landed or set()` in `classify` is
behaviourally identical to an `is None` test (the only falsy set is empty), but
`deps is not None` two lines later argues for one idiom. Style, not a defect.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] `--local ""` and `--roots ""` fail loudly instead of silently changing mode
- [ ] A test pins each, since both currently fail in the fail-open direction
- [ ] `map_children`'s fallback distinguishes an API failure from an authoritative empty result
- [ ] One idiom for presence tests across the argument handling
