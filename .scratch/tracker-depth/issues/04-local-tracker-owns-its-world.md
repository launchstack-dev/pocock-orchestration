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

## What #03 left you, deliberately

Six GitHub-only shape checkers are still module-level — `issue_number`,
`named`, `text_field`, `body_text`, `name_list`, `issue_row`, about 110 lines.
Each has exactly one caller, the last of them `GitHubTracker.load`. By the
deletion test they belong inside that adapter; `#03` left them because its
checkboxes named only `load_github`, `landed_refs` and `Deps`, and moving them
shrinks nothing on its own.

They are exactly what this ticket's *"no module-level helper is called by
exactly one tracker adapter any more"* criterion comes for, so this ticket is
larger than its title suggests: it is **both** adapters' helpers, not just the
local one. The ~110 lines are the bulk of it.

That criterion is the real test of whether `#03` deepened the module or only
relocated it. If these six move in and the file does not shrink, the fold is
rearranging rather than absorbing — report that rather than continuing.

**Blocked by:** 01, 03

**Status:** open

- [ ] `load_local` no longer exists as a module-level name
- [ ] `landed` and `warning()` keep their behaviour and their stated reasons
- [ ] No module-level helper is called by exactly one tracker adapter any more
- [ ] Full suite green, ruff clean, runs on system Python 3.9
