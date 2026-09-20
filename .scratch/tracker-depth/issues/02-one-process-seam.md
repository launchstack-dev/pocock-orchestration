# 02 — One declared interface to the world

**What to build:** every process call crosses one injectable interface. No
`subprocess.run` outside it.

## Parent

`.scratch/tracker-depth/spec.md`

## What to build

There are four `subprocess.run` sites — `frontier:148` (`gh_json`), `438`
(`landed_refs`), `459` (`git_output`), `526` (`Deps.blockers_of`) — each
repeating the same `FileNotFoundError` / `CalledProcessError` handling. Two of
them bypass the seam built for them: `landed_refs` goes around `git_output`,
`Deps.blockers_of` goes around `gh_json`.

Declare the process seam once, injectable, and route all four through it.

This is the prefactor: it makes tickets 03 and 04 easy rather than possible, so
it lands first.

## Notes for the implementer

- **What a failed call means must stay decided per caller.** `git_output`
  returns `None` because its callers treat every failure alike; `gh_json` raises
  `TrackerError`; `Deps` latches a warning and fails open on native edges.
  Collapsing those three into one policy is a behaviour change and is **not**
  what this ticket asks for. One interface to the world, three readings of its
  failure.
- The `Deps` fail-open latch and `warning()` must keep firing on exactly the
  conditions they fire on today. There is a test class on this
  (`test_frontier.py:968-1085`); it must not need editing.
- `GitHubTracker(deps=None)` has 24 test sites and zero production callers, and
  `landed_refs(known_issues=None)` is reached only from `test:211-214`. Leave
  both alone here — ticket 03 retires them, and doing it in two places twice is
  how a refactor loses its thread.

**Blocked by:** None — can start immediately.

**Status:** claimed (autopilot)

- [ ] `grep -n 'subprocess.run' bin/frontier` returns exactly one site
- [ ] `git_output` still answers `None`, `gh_json` still raises `TrackerError`,
      and `Deps` still latches — each proven by an existing test that did not change
- [ ] The interface is injectable per adapter, not a module-level global
- [ ] Full suite green with no test edited except to construct the new interface
- [ ] ruff clean, runs on system Python 3.9
