# 16 — Make `--help` answer the question

**What to build:** `bin/frontier`'s argparse flags carry no `help=` strings, so
`frontier --help` prints bare flag names and nothing else — no descriptions, no
exit codes.

```
options:
  --label LABEL
  --map MAP
  --local LOCAL
  --scan
```

This matters because `writing-for-agents` says to leave one-command lookups to
the environment rather than caching them in prose, "where they cannot go stale".
Ticket #09 went to apply that and found the environment does not answer: the
non-obvious parts — that `--local` takes a feature under `.scratch/`, that
`--allow-dirty` means the dirt is yours — exist only in the docs that were
supposed to stop restating them. So the docs cache the flags because `--help`
cannot be relied on, and #09 could only half-close its own finding.

Fix the tool, then the prose can shrink to a pointer.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] Every flag has a `help=` string saying what it takes and what it does
- [ ] `--help` states the exit-code set, which the module docstring already documents
- [ ] A test pins that each flag is documented, so a new flag cannot arrive bare
- [ ] `SKILL.md` and `README.md` drop whatever `--help` now answers, keeping only what it cannot
