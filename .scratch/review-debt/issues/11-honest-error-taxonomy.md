# 11 — Finish the error taxonomy

**What to build:** two gaps the #03 review found. Both are pre-existing, neither
is a regression, and together they are the difference between the error model
being nearly honest and being honest.

1. **The parse sits outside the guard.** `gh_json` catches
   `CalledProcessError` but then does `return json.loads(out or "[]")` outside
   the `try`. Malformed `gh` output raises `json.JSONDecodeError`, not
   `TrackerError`, so a `--scan` across several repos dies with a traceback
   instead of noting the one bad repo and carrying on. Reproduced by the
   reviewer. `map_children`'s `{int(n) for n in rows}` has the same shape.
   Ticket #03 claimed "a tracker that cannot be read raises a `TrackerError`";
   this is the part that is not yet true.

2. **`die()` is overloaded, and exit 3 is not a failure.** "Nothing workable"
   is a normal outcome, but one of its two paths goes through `die()` — so
   `run()`'s empty-tracker case prints `frontier: tracker holds no issues` with
   an error prefix on stderr, while `return 0 if frontier else 3` a few lines
   later prints nothing for the same meaning. `scan()` repeats it. There is a
   third thing wanting a name: a *nothing-to-do* notice, distinct from `die()`
   (fatal) and `TrackerError` (recoverable).

While there: `gh_json` re-raises inside an `except` without `from err`. Ruff's
`B` rules are not selected so it is not a violation, but the chaining costs
nothing.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] Malformed tracker output surfaces as `TrackerError`, so `--scan` notes the repo and continues
- [ ] A test reproduces the malformed-output case and pins the per-repo note
- [ ] "Nothing workable" takes one path with one voice, and does not print an error prefix
- [ ] `run()` and `scan()` agree on how exit 3 is produced
- [ ] `TrackerError` is raised with `from err` where it wraps another exception
