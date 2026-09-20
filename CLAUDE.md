# pocock-orchestration

A global `/autopilot` skill that drives Matt Pocock's engineering skills. See
[README.md](README.md) for what it does and why.

`skills/autopilot/` is symlinked into `~/.claude/skills/autopilot`, so edits here
are live immediately — there is no build or install step.

## Working in this repo

- `python3 -m pytest -q` runs the tests. They pin the frontier's status
  precedence and edge parsing, which is the safety story of the whole skill.
- `ruff check skills/autopilot/bin/frontier` reports clean, and should stay
  that way. Remaining work is tracked as tickets in `.scratch/review-debt/`.
- `bin/frontier` is extensionless so it can run as `frontier`, which means
  its bytecode cache is named `frontiercpython-*.pyc` — no dot, because there
  is no extension to replace. **The test suite writes it, every run.**
  `conftest._load` uses a `SourceFileLoader`, and that compiles and caches like
  any import; `py_compile` is one way to produce the file but not the usual one,
  and the earlier version of this bullet blamed it wrongly.
  Where it lands depends on the interpreter, and neither is `git status`-visible:
  Python 3.13 writes `skills/autopilot/bin/__pycache__/` (gitignored), while
  macOS's system 3.9 redirects to
  `~/Library/Caches/com.apple.python/<abs path>/`, outside the repo entirely —
  so `rm -rf __pycache__` does not clear the 3.9 one.
- **The stale-bytecode window is real but narrow, and mutation testing is the
  one thing shaped to hit it.** `importlib.invalidate_caches()` does not close
  it: that clears finder caches, while `get_code` still accepts a `.pyc` whose
  `(source mtime truncated to seconds, source size)` matches. So staleness needs
  two source writes straddling one compile, in the same second, at the same byte
  length. A `pytest` run takes ~5s, so an ordinary edit-then-test cycle always
  recompiles and no sequence using the suite could be constructed. But
  mutate → compile → restore is exactly that three-step shape, and an
  equal-length operator flip (`==`→`!=`, `is`→`in`) satisfies the size half for
  free. It is safe today only because the compile is a slow pytest run. Add a
  fast import-level check — `python3 -c 'import frontier'`, a `--collect-only`
  warm, a loader-based lint — and a same-size mutation lands inside the window,
  reporting as **survived**: wrong in the reassuring direction, like the two
  no-op-mutation traps above.
- When changing the frontier's behaviour, add the test first. Every regression
  found so far has been a fail-open one, where a blocked or claimed ticket
  reported as workable.
- **A surviving mutation can mean the code path is unobservable, not untested.**
  Before writing a test to pin one, try to construct any input where the two
  versions differ. If none exists the mutation is equivalent, and a test written
  against it passes both ways — a test that cannot fail, which is worse than no
  test because it reads as coverage.
- **Confirm a mutation actually applied before trusting it.** A find/replace
  whose pattern does not match is a no-op, and the run then reports all tests
  passing — indistinguishable from a mutation the tests failed to catch, and
  wrong in the reassuring direction. This has happened twice here, both times
  from a regex expecting a trailing comma the source did not have. Assert the
  pattern was found, and `cmp` against a backup, before reading the result.
- **Do not build an ordering test on small sequential ints.** `hash(int) == int`
  in CPython, so `set(range(1, 12))` iterates ascending and a test using those
  ids passes even when the code under test has stopped sorting. Ids in the 20s
  and up genuinely iterate out of order (`set(range(22, 33))` yields 32 first).
  A mutation that survives is the only way you find this out.

## Agent skills

### Issue tracker

Issues live as markdown files under `.scratch/<feature>/`. See
`docs/agents/issue-tracker.md`.

### Triage labels

The five canonical roles, unchanged. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context. See `docs/agents/domain.md`.
