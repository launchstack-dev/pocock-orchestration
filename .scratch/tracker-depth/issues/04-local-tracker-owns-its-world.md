# 04 — `LocalTracker` owns the local world

**What to build:** the same treatment for the local adapter — `load_local` folds
in, and the adapter stops depending on module-level helpers.

## Parent

`.scratch/tracker-depth/spec.md`

## Notes for the implementer

`LocalTracker` is already the deeper of the two, so this is the smaller half.
The thing to check is that it is deep because it *owns* its implementation and
not because it simply does less: `landed` returning a constant `set()` and
`warning()` inheriting `None` are real answers, and the docstrings explaining
why they are constant must survive the move.

Ticket 01 will already have given this adapter its children-of-a-map answer.
Build on that rather than reintroducing a second path to it.

**Blocked by:** 01, 03

**Status:** open

- [ ] `load_local` no longer exists as a module-level name
- [ ] `landed` and `warning()` keep their behaviour and their stated reasons
- [ ] No module-level helper is called by exactly one tracker adapter any more
- [ ] Full suite green, ruff clean, runs on system Python 3.9
