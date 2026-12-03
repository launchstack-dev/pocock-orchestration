# 01: The guard declares the guarded stops; prose points to it

Status: resolved (merged to integration)
Blocked by: None (can start immediately)
Weight: Standard — it restructures a safety guard's patterns under an existing test suite, with no new seam or global config.

## Parent

`.scratch/hard-stops/spec.md`

## What to build

This is the tracer bullet. Each guarded-stop category in the run guard gets one name and one comment, and is declared once. A blocked command's message names its category. `status` exists in a minimal form that prints at least the `stops:` line; ticket 02 completes it. The prose stops restating lists:

- build's **Hard stops** becomes the one block: guarded stops are "the categories `run-guard.sh status` lists", followed by the judgment list (a PR that adds a migration, emails real customers, or changes production config or secrets handling never merges without the user; any other irreversible action waits);
- the run intro drops its list and says the guard holds the guarded stops while the merge gate holds the judgment ones;
- README:76 becomes a one-line pointer;
- setup describes the deny rules as an always-on subset of the `force-push` and `push-to-main` categories.

Categories: `deploy`, `remote-data`, `secrets`, `live-money`, `force-push`, `push-to-main`, `admin-merge`. `remote-data` widens the old remote-migration pattern to any `wrangler`/`void` command with `--remote`. Every other regex carries over unchanged.

With a run active, a payload the guard can't parse (for example, `jq` missing) blocks instead of passing.

## Acceptance criteria

- [ ] Every block and allow case in today's `tests/test_run_guard.py` still holds.
- [ ] A category-completeness test reads `status`'s `stops:` line. It asserts that the set equals a dict of category → example, and that each example exits 2 with `[<category>]` in stderr.
- [ ] `wrangler d1 execute DB --remote --command "…"` is blocked and `wrangler d1 execute DB --local …` is allowed.
- [ ] With a run active and no `jq` on PATH, the hook exits 2.
- [ ] No doc outside the script lists the guarded categories. SKILL.md build's Hard stops, the run intro and README:76 point to the guard. The run intro no longer calls customer email or production config mechanical.
- [ ] The script stays around 60 lines or fewer. `python3 -m pytest -q` is green.
