# 03 — Replace `except SystemExit` control flow with a real error

**What to build:** a tracker that cannot be read raises a `TrackerError` the
caller handles, instead of `die()` exiting and two call sites catching
`SystemExit` to carry on.

Two things are wrong today: `die()` has already printed `frontier: <msg>` to
stderr before the catch, so the user sees an error the program then treats as
handled; and the handler swallows *any* `SystemExit`, including one raised for a
different reason deeper in `gh_json`.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] `TrackerError` is raised by the tracker readers and converted to an exit once, at the top level
- [ ] No `except SystemExit` remains
- [ ] An unreadable repo inside `--scan` is reported per-repo without printing a stray error line
- [ ] Exit codes are unchanged: 0 workable, 3 nothing workable, 4 tracker unreadable
