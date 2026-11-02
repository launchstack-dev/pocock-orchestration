# 04 — One brief core, and the two briefs nobody wrote

**What to build:** the shared brief core stated once (evidence supremacy, the
budget line, the evidence demand). Each brief lists only its additions. The
reviewer and repair briefs get written.

## Parent

`.scratch/drive-loop/spec.md`

## Notes for the implementer

- "Every brief carries both blocks" is restated four times, in the skill and in
  each mode. Yet the skill's own list of what a brief carries omits evidence
  supremacy.
- The **reviewer brief** adds the fixed point (the pre-ticket commit), the spec
  path, and the scrap-rule check (type casts, repeated workarounds against the
  design). Without the spec path, `code-review` asks the user where the spec is,
  and that stalls an unattended run.
- The **repair brief** adds the review findings and the instruction to amend the
  commit, not add a new one.

**Blocked by:** 02, 03

**Status:** resolved

- [x] The brief core is stated once; modes list only their additions
- [x] The reviewer brief exists and passes the fixed point and the spec path
- [x] The repair brief exists
- [x] Full suite green, including ticket 03's consistency test

## Comments

Carried from tickets 02 and 03 (2026-11-02):
- Step 0 code picks one `$SKILLS` dir by `tdd/`; the routing table and its test resolve each skill by name. Make the briefs resolve per name.
- The architecture-review row spawns a sub-agent, which the brief line forbids. ARCH-MODE's dispatch brief must say the reviewer walks the codebase itself.
- A resumable claim whose blocker reopened goes to skip, which writes nothing, so the stale claim stays. The skip row should release a resumable claim it can't drive.

autopilot verdicts (2026-11-02, run 2):
- **Frontier:** pass. `FRONTIER #4`; budget 0 + 5 ≤ 15.
- **Suite:** pass on the uncommitted work: 202 passed, ruff clean. The driver also exercised `skill()`, which resolved `cso` and `code-review` and returned 1 for a missing name.
- **Acceptance boxes:** pass, all four ticked.
- **Review:** miss against `1f53b52`. This was the first reviewer briefed from SKILL.md's new reviewer brief. Two hard findings:
  - (H1) The skip-row release of a resumable claim could free a *live* claim held by another session. `bin/frontier`'s `mine` is set by the label alone, and the reviewer reproduced it with a local simulation. This reverses carried item 3: skip now reports a stale claim and doesn't release it.
  - (H2) Five junk files in the commit. The *driver* caused them: a `sed` range fed into `bash -c` executed SKILL.md as shell, and `git add -A` committed the result. The lesson is in memory.
  - The reviewer also reported the brief's gaps: how to bound `code-review`'s axis agents, and whether extra-check findings block review-clean. Both are now fixed in the brief.
- **Repair:** used. `repair: spent`.
- **Repair re-check:** pass against `4d1035d`. 202 passed, the tree has no junk files, and all seven fixes are traced in `git diff 1f53b52 4d1035d`.
