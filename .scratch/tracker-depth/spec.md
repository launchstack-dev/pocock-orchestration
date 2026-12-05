# Spec — Deepening the tracker adapter

Status: wontfix

Source: `/improve-codebase-architecture` run of 2026-09-19, candidate **A**
(`Strong`), plus the correctness finding that run surfaced. Report archived at
`$TMPDIR/architecture-review-20260919-232308.html`.

## The problem

The `Tracker` seam is real and well placed. Two adapters sit at it and a caller
observes them differing in five ways: the edge grammar (`#N` required vs bare
numbers), where a claim lives (assignee vs a `Status:` line), whether LANDED can
ever be non-empty, the default scope and its title, and whether `warning()` can
fire. That is a seam something actually varies across.

The **adapter behind it is shallow**. `GitHubTracker.load` is one line
delegating to `load_github`; `edges_of` delegates to module-level `blockers_of`
plus an injected `Deps`; `landed` delegates to `landed_refs`. The implementation
that would give the adapter its depth lives outside it, and each piece reaches
the world on its own — **four `subprocess.run` sites** (`frontier:148, 438, 459,
526`) repeating the same `FileNotFoundError` / `CalledProcessError` handling.

**Two of those four bypass the seams built to contain them.** `gh_json` is the
one `gh` seam, and `Deps.blockers_of` goes around it. `git_output` is the one
`git` seam, and `landed_refs` goes around it. The deletion test run in that
direction is the decisive evidence: deleting `gh_json` and `git_output` would
make the handling reappear at four sites — which is already the state.

It shows up hardest in the tests. **Fourteen hand-rolled fakes of one
dependency**: twelve `fake_run` variants dispatching on `cmd[0] != "gh"`,
substring-matching `"blocked_by"` / `"sub_issues"` and keying on `os.getcwd()`
basename, plus `gh_shim` and `git_shim`. Each is an adapter for a seam the
source never declared. `codebase-design`: *"the interface is the test surface"*
— there is no interface at the process seam, so every test builds its own.

## The correctness finding

`run()` builds a `MapScope` on `args.map is not None`, **without consulting the
tracker** (`frontier:1364`). `MapScope.select` calls `map_children`
(`frontier:601`), which calls `gh_json` unconditionally (`frontier:611`). So a
local-markdown run with `--map N` shells out to GitHub.

Proven by stubbing `gh_json` and running `MapScope(5).select()` against a real
`LocalTracker`: one call, `['api', 'repos/:owner/:repo/issues/5/sub_issues',
'--jq', '[.[].number]']`.

It fails **open**. `map_children` returns GitHub issue numbers and intersects
them with local ticket ids. This repo's local ids are `1..17` — the range a
young repo's issue numbers occupy — so a live `gh` would not error. It would
succeed on the wrong numbers and print a frontier that looks entirely normal.

Not reachable today: this checkout has no remote, so `gh` fails and
`children_by_body` takes over. Reachable the moment a remote exists. The test
pinning `--map 0` in local mode (`tests/test_frontier.py:1546-1565`) is green
*because* that `gh` call fails in `tmp_path` — an accident of the environment,
not a pinned behaviour.

Two docstrings assert the opposite of what the program does:

- `frontier:212` (`Tracker`) — nothing downstream asks which tracker it is on
- `frontier:800` (`LocalTracker`) — *"this adapter has nothing left to ask `gh`
  or `git` for"*

## What "right" looks like

- Every process call crosses **one declared interface**, injectable per adapter.
  No `subprocess.run` outside it.
- `GitHubTracker` owns the GitHub-shaped world: the issue read and its shape
  checks, the native-dependency cache and its fail-open latch, the commit-log
  read, the edge grammar, `warning()`. `LocalTracker` owns the local one.
- `Scope` adapters are **pure predicates**. None performs I/O; none can raise
  `TrackerError`. Children-of-a-map is a question the tracker answers, like
  `edges_of`.
- The tests construct an adapter and a fake runner, not fourteen shapes of fake.

## What must not change

- The five observable differences between the two tracker adapters. They are
  what makes the seam real; collapsing any of them removes the variance the
  seam exists for.
- **The two edge grammars stay separate.** Ticket `review-debt/05` and the
  rationale at `frontier:220-226` record that decision. Relocating a grammar
  into its adapter honours it; *merging* the grammars overturns it, and that is
  not in scope here.
- The five statuses and their precedence, the `(status, id)` ordering, the exit
  codes and their meanings, and every JSON key.
- Fail-closed behaviour throughout: an edge naming an issue that cannot be seen
  counts as unmet.

## Out of scope

Candidates C, D, E and F from the same report. The report's own recommendation
is to re-run the review after this lands, because all four read differently once
the adapter owns its implementation.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Comments

- 2026-12-03, triage:
  > *This was generated by AI during triage.*

  wontfix (superseded): this targets the previous engine (`bin/frontier`, QUEUE-MODE, `--arch`, the Drive loop), which commit 4b43dfc deleted when autopilot became a thin sequencer. Nothing here was rejected; the code it describes no longer exists.
