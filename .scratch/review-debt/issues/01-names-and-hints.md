# 01 — Honest names and accurate type hints in bin/frontier

**What to build:** every identifier in `bin/frontier` says what it holds, and
every module-scope function's hints are true. Pure rename and annotation — no
behaviour changes, so the test suite is the proof.

This lands first because it touches many lines across the file. Doing it before
the structural tickets keeps their diffs readable.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] `ruff check` reports no `E741` (currently `l` at 5 sites)
- [ ] `a` (argparse namespace), `sel`, `cands`, `bl`, `st`, `flight` renamed to say what they hold
- [ ] `die()` is annotated `NoReturn`, not `-> None` — it never returns
- [ ] `load_github`'s value type is specified rather than a bare `dict`
- [ ] `python3 -m pytest -q` still reports 36 passed
- [ ] `frontier --map`, `--local`, `--scan` and `--json` all behave as before
