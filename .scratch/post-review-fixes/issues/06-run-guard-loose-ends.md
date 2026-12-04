# 06: Run guard loose ends

Status: built, in PR #21 (parked on D3 in the spec)
Blocked by: None (can start immediately)
Weight: Standard. A script that enforces the run's hard stops, so it needs the `/cso` and `/adhd` reviews.

## Parent

`.scratch/post-review-fixes/spec.md`

## What to build

Review-debt 25's accepted proposal is the contract:

- launch makes the run id from the repo folder name plus the launch time to the minute;
- `on` is atomic;
- an unreadable marker's block message names how to clear it;
- `run-guard.sh` is trimmed toward its spec's size where that costs no check.

The block message keeps its `off` line.

## Acceptance criteria

- [x] The run id is made to the minute in launch's **Brief**, run's example, GLOSSARY's **Run id** and the docs. A resume still reuses the active id.
- [x] Two concurrent `on` calls: exactly one succeeds (test).
- [x] An unreadable marker's block output names a remedy (test).
- [x] `run-guard.sh status` and the guarded categories are unchanged.
- [ ] (waits on D3 in the spec) `/cso` and `/adhd` have run on `run-guard.sh`. Their findings are fixed or listed for the owner.
- [x] `python3 -m pytest -q` is green.

## Comments
