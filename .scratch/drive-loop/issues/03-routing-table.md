# 03 — The routing table, and a test that fails when a skill pack upgrades

Status: wontfix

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

**Status:** resolved

- [x] One routing table with owner, pack, invoke/read, cut steps and behaviour facts per job
- [x] Invoke vs read is derived from frontmatter; the separate skill lists are gone
- [x] Mode documents name jobs, not skills
- [x] A test fails, naming the skill, when a routed skill disappears, flips its invocation flag, or changes its `SKILL.md` fingerprint
- [x] The test skips with a stated reason when the skills directory is absent
- [x] The test asserts gate routes resolve to outcome rows and no mode restates escalation
- [x] Shown failing once: change a fingerprint, watch the test name the skill, restore it
- [x] Full suite green, ruff clean

## Comments

autopilot verdicts (2026-11-02). This is the first ticket driven under ticket 02's gate list; how each gate behaved:
- **Frontier:** pass. `FRONTIER #3` re-read immediately before the claim, and the budget check (10 + 5 ≤ 15) passed before dispatch.
- **Suite:** pass against the uncommitted work. 198 passed, ruff clean, run by the driver. By ticket 02's rule this verdict can't be reused on a resume, because it ran before the commit.
- **Acceptance boxes:** pass. All 8 ticked. "Shown failing once" was reproduced by the driver: setting cso's fingerprint to `000000000000` gives `routed skill 'cso' changed … update the fingerprint`. Pointing `AUTOPILOT_SKILL_ROOTS=/nonexistent` skips with the reason stated.
- **Review:** miss against `e14c815`. Two hard findings: a `—` fingerprint exempted any pack, a fail-open the reviewer reproduced on cso; and this record was missing. Five smells.
- **Repair:** used. `repair: spent`. Fixed the `—` exemption, the full owner set, per-clause route checks, keyword-based escalation detection, and the re-fire prose that duplicated the table.
- **Repair re-check:** pass against `aee1a4b`. 201 passed. The driver reproduced `—` on cso: `a fingerprint of — exempts only repo-local owners, but its Pack is 'gstack'`. Each fix was traced in `git diff e14c815 aee1a4b`.
- **How the gates behaved:** they worked as written. The one friction point: the gates assume review means `code-review`, so a ticket's own "record in `## Comments`" criterion only surfaces at Review. Recording verdicts as each gate returns (ticket 02's rule) would have caught it at Suite.
- **Left for later (smells not repaired):**
  - Step 0's code picks one `$SKILLS` directory by `tdd/`, while the table and test resolve each skill by name. Ticket 04 should resolve per name.
  - The jobs-not-skills test only sees names in backticks.
  - ARCH-MODE miss clauses carry no per-clause route, so the per-clause check excludes that file.
  - `triage`'s fingerprint doesn't cover `AGENT-BRIEF.md`.
  - The architecture-review row's sub-agent conflicts with the budget line (ticket 04).
  - cso can use up to 6 agents; ticket 05 must make it run without the Agent tool.

- 2026-12-03, triage:
  > *This was generated by AI during triage.*

  wontfix (superseded): this targets the previous engine (`bin/frontier`, QUEUE-MODE, `--arch`, the Drive loop), which commit 4b43dfc deleted when autopilot became a thin sequencer. Nothing here was rejected; the code it describes no longer exists.
