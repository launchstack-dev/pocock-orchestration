# 03 — The routing table, and a test that fails when a skill pack upgrades

**What to build:** one routing table, job → owning skill, with each skill's
behaviour facts. Plus a test that keeps the table true across gstack and
Pocock-skills upgrades.

## Parent

`.scratch/drive-loop/spec.md`

## Notes for the implementer

- **Jobs and owners** (from the spec): implement → `implement` (read, last two
  steps cut) with `tdd`; review → `code-review`; prove → the repo's
  `verify-<app>` skill, else skip; security → `cso`; research → `research`;
  prototype → `prototype`; debug → `diagnosing-bugs`; hand-over → `triage`'s
  agent brief. gstack's `review`, `investigate`, `spec` and `verify` are never
  routed inside a run (`verify` edits code).
- **Behaviour facts per row:** does it spawn agents (and how many), does it ask
  the user, does it edit code — and the driver's adaptation beside each. For
  example: `code-review`'s two agents are counted; its reviewer brief passes the
  spec path so it never asks.
- **Invoke vs read is derived** from each skill's `disable-model-invocation`
  frontmatter, not listed. The three disagreeing skill lists (Step 0, the README
  and arch mode's "sixth" wrapper) go away.
- **Mode documents name jobs, not skills.**
- **Upgrade safety — the user's explicit requirement.** The skills are not
  pinned: gstack is a git checkout whose auto-update check is on, and the Pocock
  skills come from `npx skills` (which records a folder hash in
  `~/.agents/.skill-lock.json`). The table records, per routed skill, a
  fingerprint of the `SKILL.md` its behaviour facts were checked against. The
  test, resolving the skills directory the same way Step 0 does, fails
  **naming the skill** when:
  - a routed skill is missing or renamed;
  - its invoke/read classification no longer matches its frontmatter;
  - its fingerprint changed. The message says to re-read the skill, re-check
    its behaviour facts, and update the fingerprint.

  One fingerprint mechanism for both packs; do not depend on either pack's
  own lock format. If the skills directory cannot be found, the test skips
  with a reason rather than passing silently.
- The same test asserts that every gate route from ticket 02 names an
  outcome-table row, and that no mode document carries its own escalation list.
- Ticket 03 is the first one driven under the new gate list. Record how the
  gates behaved in `## Comments`.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] One routing table with owner, pack, invoke/read, cut steps and behaviour facts per job
- [ ] Invoke vs read is derived from frontmatter; the separate skill lists are gone
- [ ] Mode documents name jobs, not skills
- [ ] A test fails, naming the skill, when a routed skill disappears, flips its invocation flag, or changes its `SKILL.md` fingerprint
- [ ] The test skips with a stated reason when the skills directory is absent
- [ ] The test asserts gate routes resolve to outcome rows and no mode restates escalation
- [ ] Shown failing once: change a fingerprint, watch the test name the skill, restore it
- [ ] Full suite green, ruff clean
