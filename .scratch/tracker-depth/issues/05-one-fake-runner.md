# 05 — Fourteen fakes become one

**What to build:** the tests construct an adapter and a fake runner, not
fourteen shapes of fake.

## Parent

`.scratch/tracker-depth/spec.md`

## What to build

The suite hand-rolls fourteen adapters for a seam the source never declared:
twelve `fake_run` variants that dispatch on `cmd[0] != "gh"`, substring-match
`"blocked_by"` / `"sub_issues"` and key on `os.getcwd()` basename
(`test:949-958, 997-1010, 1208-1219`), plus `gh_shim` (`test:1911`) and
`git_shim` (`test:2103`). `StubDeps` (`test:47`) and the
`tracker.landed = lambda` override (`test:96`) are two more.

With ticket 02's interface declared, they collapse to one fake runner keyed by
command.

The `github()` helper carries a warning (`test:86-92`) that an unpinned tracker
reads **this repo's** commit log. Make that structurally impossible rather than
a convention a reader has to honour.

## Notes for the implementer

The test file's own docstring records that both shipped regressions were
**call-site** bugs — the wrong grammar for the tracker, and two edge sources not
unioned. The pure-parse tests at `test:109-160` could not have caught either.
So the win here is not tidiness: it is that precedence and classification tests
can run against a whole adapter instead of a parse function.

Two traps from `CLAUDE.md` apply directly:

- **A surviving mutation can mean the code path is unobservable, not untested.**
  Before pinning anything new, construct an input where the two versions differ.
- **Do not build an ordering test on small sequential ints.** `hash(int) == int`,
  so `set(range(1, 12))` iterates ascending and passes against code that has
  stopped sorting. Use ids in the 20s and up.

**Blocked by:** 02, 03

**Status:** open

- [ ] One fake runner; no `monkeypatch.setattr(f.subprocess, "run", ...)` remains
- [ ] `StubDeps` and the `tracker.landed` lambda override are gone
- [ ] No fake dispatches on `os.getcwd()`
- [ ] A test cannot accidentally read this repo's real commit log
- [ ] Test count does not fall without a named reason per deleted test
- [ ] Full suite green, ruff clean, runs on system Python 3.9
