# 06 — Two small correctness fixes

**What to build:** `--map 0` reaches map mode instead of silently falling
through to the label branch (`if a.map:` is a truthiness test on an int), and
the two bare `open()` calls use context managers so handles are not leaked
across a scan of many repos.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] `--map 0` selects map mode (argument presence, not truthiness)
- [ ] `ruff check` reports no `SIM115`
- [ ] `python3 -m pytest -q` still green
