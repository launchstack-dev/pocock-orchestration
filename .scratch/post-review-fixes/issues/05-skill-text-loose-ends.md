# 05: Skill-text loose ends

Status: built, in PR #21 (parked on D3 in the spec)
Blocked by: 04
Weight: Lite. Five bounded prose rules, each with a test.

## Parent

`.scratch/post-review-fixes/spec.md`

## What to build

Five behaviours. Each review-debt issue's body and the spec's Implementation Decisions are the contract.

1. **pstack-only paths (review-debt 19).** Setup's **Verify skill** step, `/autopilot verify` and `harden` each say they need pstack, by citing the skip rule's exception. The README says the same.
2. **flows wording (review-debt 20).** flows says "verify skill", and the ban test also scans flows.
3. **Verify-lifecycle tests (review-debt 21).** Four tests, one for each verify-lifecycle rule.
4. **`/cso` helper failure (review-debt 23).** In build's **Security**, a `/cso` report or log that names a helper failure counts as **partial**.
5. **TDD exemption (review-debt 27 item 4).** A ticket that adds no code skips the TDD worker. Its red-first evidence is the acceptance command failing at the base, and the build report says so.

## Acceptance criteria

- [x] Each of the five behaviours has a test that fails when its rule is deleted.
- [x] The README, GLOSSARY and docs/ agree with each changed rule.
- [x] `python3 -m pytest -q` is green.

## Comments
