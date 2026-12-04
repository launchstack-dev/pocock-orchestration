# 04: Prefactor the citation test helpers

Status: built, in PR #21 (parked on D3 in the spec)
Blocked by: None (can start immediately)
Weight: Lite. Test-only.

## Parent

`.scratch/post-review-fixes/spec.md`

## What to build

The citation tests check citations instead of restating them. The name resolver and the no-bare-numbers ban replace the hard-coded list of about 25 (section, step) pairs, and one citation regex serves every test that needs it. Review-debt 18's body is the contract.

## Acceptance criteria

- [x] There is no hard-coded list of citation pairs.
- [x] Mutation check: a dangling citation turns the suite red.
- [x] Mutation check: a citation by number turns the suite red.
- [x] Every citation test uses the one citation regex.
- [x] `python3 -m pytest -q` is green.

## Comments
