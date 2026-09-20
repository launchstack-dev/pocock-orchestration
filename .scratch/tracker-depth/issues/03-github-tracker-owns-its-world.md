# 03 — `GitHubTracker` owns the GitHub-shaped world

**What to build:** fold the implementation into the adapter, and retire the two
interface arms nothing in production takes.

## Parent

`.scratch/tracker-depth/spec.md`

## What to build

`load_github` (`frontier:390`), `landed_refs` (`428`) and `Deps` (`506`) each
have **exactly one production caller** — `frontier:653, 668, 657`, all inside
`GitHubTracker`. Deleting them as separate modules lands their bodies in the
adapter and nothing reappears elsewhere. That is the deletion test answering
"concentrates".

Move them in, along with the edge grammar and the commit grammars, so the
adapter is the one thing a caller constructs to get a GitHub-shaped world.

Retire two arms with no production caller:

- `GitHubTracker(deps=None)` — 24 test sites, zero production callers
  (`frontier:961, 1354` both pass `Deps()`). `review-debt/05` made `deps`
  required precisely so the fail-open construction is not the shorter one to
  type; this finishes that.
- `landed_refs(known_issues=None)` — its docstring says the arm is for the local
  tracker, but `LocalTracker.landed` never calls it (`frontier:818-822`). Only
  `test:211-214` reaches it. Another rationale the program disproves.

## Notes for the implementer

- **The two edge grammars stay separate.** `review-debt/05` and the rationale at
  `frontier:220-226` record that decision. Relocating `REF`/`blockers_of` into
  this adapter honours it; merging them with `LOCAL_REF` overturns it and is out
  of scope. If the move tempts you toward a merge, that is a **finding**.
- The five observable differences between the two adapters must survive intact —
  they are what makes the seam real. Listed in the spec's *What must not change*.
- Retiring an arm with 24 test sites will churn the tests. That churn is the
  ticket working, not the ticket going wrong — but every edit should be
  mechanical. A test that needs its *assertions* changed is a behaviour change
  and wants reporting.

## Two footguns #02 left for you to delete, not preserve

`#02` threads the tracker's runner onto a `Deps` still holding the default:

```python
if getattr(deps, "run", None) is run_process:
    deps.run = run
```

A reviewer confirmed that works and that no production path escapes it — both
construction sites pass a fresh inline `Deps()`. It also confirmed two ways the
shape is fragile, neither reachable today:

1. **A shared `Deps` moves the hole.** Two trackers over one `Deps`: the first
   adopts it, so the second's `is run_process` is false and *its* `edges_of`
   goes out through the **first** tracker's runner.
2. **It is one-directional.** `GitHubTracker(Deps(run=fake))` — injecting only
   on the `Deps` — leaves `load`, `landed` and `map_children` on the real
   `subprocess`. The exact mirror of the bug `#02` fixed.

Both exist only because the runner lives in two objects that must agree. Folding
`Deps` into the adapter removes the disagreement rather than guarding it, so
**do not port the adopt-the-runner block forward**. If your design still needs
it, the fold is incomplete — report that rather than keeping the guard.

**Blocked by:** 02

**Status:** claimed (autopilot)

- [ ] `load_github`, `landed_refs` and `Deps` no longer exist as module-level
      names; their behaviour lives in the adapter
- [ ] `GitHubTracker` cannot be constructed without its dependency source
- [ ] `landed_refs(known_issues=None)`'s arm is gone
- [ ] `REF`, `LOCAL_REF` and the commit grammars remain distinct regexes
- [ ] All five observable adapter differences still hold, each named by a passing test
- [ ] Full suite green, ruff clean, runs on system Python 3.9
