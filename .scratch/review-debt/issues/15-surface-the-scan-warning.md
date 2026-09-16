# 15 — A scan that degrades should say so

**What to build:** `--scan` must report a tracker's `warning()`, which it
currently drops.

When the GitHub dependencies API is unavailable, `Deps` latches
`available = False` for the whole repo and every ticket falls back to text
`## Blocked by` edges only. That is a deliberate, documented fail-open — the
alternative ends a whole scan — and it is made acceptable by being *legible*:
`warning()` returns a line saying the graph may be incomplete.

Single-scope runs print it. `print_scan` never does. So in the unattended,
multi-repo mode where a silently weaker dependency graph matters most, the
degradation is announced to nobody, and autopilot's driver reads the frontier
as if the edges were complete.

Found while repairing #11; the "keep the catch wide, `warning()` surfaces it"
rationale is only true for single-scope runs today.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] `--scan` prints each repo's warning where the repo is reported
- [ ] `--scan --json` carries it too, so a driver can read it
- [ ] A test pins both, with the dependencies API stubbed unavailable
- [ ] The rationale comment in `Deps.blockers_of` stops being conditionally true
