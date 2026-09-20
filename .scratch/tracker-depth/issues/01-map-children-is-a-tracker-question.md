# 01 — A local run must never reach GitHub

**What to build:** children-of-a-map becomes a question the **tracker** answers.
`Scope` adapters go back to being pure predicates.

This is the correctness ticket. It is filed on its own because it is a bug, not
a refactor: it should land whether or not the rest of this effort proceeds.

## Parent

`.scratch/tracker-depth/spec.md`

## The defect

`run()` builds a `MapScope` on `args.map is not None` without consulting the
tracker (`frontier:1364`). `MapScope.select` calls `map_children`
(`frontier:601`), which calls `gh_json` unconditionally (`frontier:611`).

Reproduce it before you change anything — this is the regression test's subject:

```python
tracker = f.LocalTracker("review-debt")
issues = tracker.load()
f.gh_json = spy          # record the call, raise TrackerError
f.MapScope(5).select(issues, set(issues))
# -> ['api', 'repos/:owner/:repo/issues/5/sub_issues', '--jq', '[.[].number]']
```

It fails **open**: `map_children` returns GitHub issue numbers and intersects
them with local ticket ids, which here are `1..17` — the range a young repo's
issue numbers occupy. A live `gh` would not error; it would succeed on the
wrong numbers and print a normal-looking frontier.

## What to build

- `Tracker` gains a children-of-a-map question, answered by each adapter:
  GitHub from the sub-issue API with the existing body fallback, local from
  bodies alone. The **empty-list-is-authoritative** rule at `frontier:604-609`
  must survive — an API answering `[]` has said the map is childless, and
  treating that as failure hands a childless map every ticket whose body names
  it.
- `MapScope` stops doing I/O and stops being able to raise `TrackerError`.
- The two docstrings that assert the opposite of the program are corrected:
  `frontier:212` (`Tracker`) and `frontier:800` (`LocalTracker`, *"has nothing
  left to ask `gh` or `git` for"*).

## Notes for the implementer

`CLAUDE.md`: **add the test first.** Every regression found in this repo has
been fail-open, and this is another. The test must fail against current `HEAD`
for the right reason — a `gh` call that should not happen — and not merely
because a fixture is absent.

`tests/test_frontier.py:1546-1565` pins `--map 0` in local mode and is green
*because* the `gh` call fails in `tmp_path`. That is an accident of the
environment, not a pinned behaviour. Rewrite it so it would stay green in a
checkout **with** a remote; if you cannot, say so rather than leaving it.

Do not `py_compile` `bin/frontier` — it leaves a `.pyc` that shadows the source.

**Blocked by:** None — can start immediately.

**Status:** claimed (autopilot)

- [ ] A test fails on current `HEAD` proving a `LocalTracker` run with `--map N`
      reaches `gh`, and passes after the fix
- [ ] No `Scope` adapter performs I/O or can raise `TrackerError`
- [ ] An empty sub-issue list still means "childless", not "failed"
- [ ] `--map` against a GitHub tracker behaves exactly as before, fallback included
- [ ] `frontier:212` and `frontier:800` no longer claim something the program disproves
- [ ] `test_frontier.py:1546-1565` no longer depends on `gh` failing
- [ ] Full suite green, ruff clean, runs on system Python 3.9
