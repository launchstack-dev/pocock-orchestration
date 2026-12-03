# 03: Triage records build order and parallelism

Status: ready-for-agent
Blocked by: None (can start immediately)
Weight: Lite. One rule in `/autopilot triage`, plus its test.

## Parent

`.scratch/post-review-fixes/spec.md`

## What to build

When `/autopilot triage` groups `ready-for-agent` issues, the grouping carries the build order, and the owner sees which work runs in parallel before approving it.

- **One group, one spec.** Issues that edit the same files, or where one needs another done first, go in one group. That group becomes one spec, and `to-tickets` writes its `Blocked by:` edges. Never split a group by theme.
- **Separate groups must be independent.** Two groups that end up in separate builds share no files and need no order between them. That makes it safe for launch to name them together and for the run to build them at the same time.
- **Triage shows the waves before asking for approval.** For each spec it prints the waves, as build's **Show the order** does, collisions included. Across groups it says that they are independent.
- **The end of triage.** The list of build commands is not an ordering mechanism. If two commands would have to run in order, their issues belong in one group.

## Acceptance criteria

- [ ] Triage's grouping step requires dependent or file-sharing issues to be one group (one spec with edges).
- [ ] Triage's grouping step requires separate groups to be independent, and says so in its output.
- [ ] Triage shows the waves before the owner approves the grouping.
- [ ] `tests/test_skills.py` has a test that fails when the rule is deleted.
- [ ] Any doc that describes triage's grouping agrees (docs/how-it-works.md Tickets section, README).
- [ ] `python3 -m pytest -q` is green.

## Comments
