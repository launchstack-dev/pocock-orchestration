# Spec: skill-text loose ends from earlier reviews

Status: ready-for-agent

Source: `/autopilot triage` on 2026-12-03, review-debt 18, 19, 20, 21, 23 and 27 item 4. Each review-debt issue's body is the contract for its behaviour. The owner approved the grouping: one spec, two tickets, one PR. Build after `.scratch/run-loop-fixes/` merges.

## Problem Statement

Earlier PR reviews deferred six small gaps in the skill text and its tests.

- The citation test hard-codes about 25 pairs, so it works as a change detector rather than an independent check.
- The pstack-only paths don't say they need pstack.
- flows uses the banned term "verify map".
- Four verify-lifecycle rules have no test.
- A `/cso` run whose helper failed can count as clean.
- A ticket with no code has no TDD-worker case.

## Solution

1. Prefactor the citation helpers.
2. Close the five prose gaps, each with a test that fails without its rule.

## User Stories

1. As a maintainer, I want the citation test to check citations rather than restate them, so that renaming a step doesn't mean editing a list by hand.
2. As a maintainer, I want one citation regex, so that every citation test agrees on the shape.
3. As an owner without pstack, I want `--prove`, `/autopilot verify` and `harden` to say they need pstack, so that they don't fail silently.
4. As a reader of flows, I want the glossary's term "verify skill", so that two skills don't name one artifact two ways.
5. As a maintainer, I want the four verify-lifecycle rules pinned by tests, so that deleting one turns the suite red.
6. As an owner, I want a `/cso` run with a named helper failure treated as partial, so that a degraded audit never counts as clean.
7. As a run lead, I want a ticket with no testable behaviour to skip the TDD worker, using its acceptance command failing at the base as red-first evidence, so that I don't improvise.

## Implementation Decisions

- **The citation helpers (18).** The name resolver and the no-bare-numbers ban replace the hard-coded pair list. One citation regex serves every citation test.
- **pstack-only paths (19).** Each one cites the existing pstack skip rule's exception once, and the README rows say the same.
- **flows wording (20).** flows changes to "verify skill", and the verify-map ban test also scans flows.
- **Verify-lifecycle rules (21).** Four tests, one per rule.
- **`/cso` helper failure (23).** In build's **Security**, a report or log that names a helper failure counts as **partial**, so the PR parks with the prerequisite named. Reporting the quirk upstream to gstack is the owner's job, not this spec's.
- **TDD exemption (27 item 4).** It goes in the `## Roles` TDD-worker paragraph and covers only tickets that add no code (data, docs or config). The build report says the exemption was used.
- **Citations.** Steps are cited by name. Grep README, GLOSSARY and docs/ for restatements before pushing.

## Testing Decisions

- The seam is `tests/test_skills.py`. Each behaviour gets a test that fails when its rule is deleted (mutation check). Back the file up to the scratchpad; never use `git checkout --` to undo a deliberate break.
- Expected strings are lowercase, because the step-text helper lowercases.
- Run `tests/test_skills.py` while iterating. The full suite runs once before the push.
- There is no deployed environment.

## Out of Scope

- Review-debt 22, 24 and 27 items 1–3. The architecture-review plan covers them.
- Any change to the scripts. `.scratch/script-hardening/` covers those.

## Tickets

- `.scratch/skill-hygiene/issues/01-prefactor-citation-helpers.md`
- `.scratch/skill-hygiene/issues/02-skill-text-loose-ends.md`

## Comments
