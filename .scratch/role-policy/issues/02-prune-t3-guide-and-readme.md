# 02: The T3 guide becomes the T3 adapter; README stops restating

**What to build:** a reader of the T3 guide finds only T3 mechanics, and a reader of
the README is pointed to the skill and the routes file instead of copies. Each neutral
rule now lives once, in the skill's `## Roles`.

See the spec's "The seam" and "Pass-throughs deleted" decisions.

Blocked by: 01

Status: resolved (PR #9, 8c4ef72)

Weight: Lite. It deletes and repoints prose in two documents, with no behaviour change beyond what 01 already made.

## Acceptance criteria

- [ ] **T3 guide.** The neutral rules it states become one-line references to the skill's `## Roles`:
  - the resolution order;
  - the retry and escalation counts and what counts as a failure;
  - the record's neutral fields.

  These T3 mechanics stay:
  - capability discovery and exact IDs;
  - `delegate_task` briefs and isolation;
  - the task ID, thread link and `clientRequestId`;
  - "a wait timeout leaves the child attached";
  - confirming termination before replacing a writer;
  - the route editor and the stage table;
  - cleanup.
- [ ] **The T3 guide's closing-check route line is deleted.** That is the line routing run step 6 to independent code review; the skill's step now names the role.
- [ ] **The T3 guide's review-route selection** (by weight and diff) stays, and refers to the review duties in `## Roles` for which reviews happen.
- [ ] **README:**
  - The Models section is deleted.
  - "The rules autopilot adds" is deleted.
  - The "only three rules" sentence points to the skill's own list of its rules.
  - The `--builder` and `--judge` bullets say "run override of the builder or judge routes; see `/autopilot routes`".
- [ ] **No README line restates a model assignment** or the arbiter and merge-gate rules.
- [ ] **The test** from 01 asserting no model names in the T3 guide still passes, and `python3 -m pytest -q` is green.

## Comments

Replaced the T3 guide’s duplicated role policy with references to the skill, kept T3 dispatch and recovery mechanics, and trimmed the README’s model and review rules.

- 2026-12-03: selection by weight and diff moved to `## Roles`; T3 restates nothing (ticket 03).
