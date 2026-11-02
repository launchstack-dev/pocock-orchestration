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

**Status:** ready-for-agent

- [ ] The brief core is stated once; modes list only their additions
- [ ] The reviewer brief exists and passes the fixed point and the spec path
- [ ] The repair brief exists
- [ ] Full suite green, including ticket 03's consistency test

## Comments

Carried from tickets 02 and 03 (2026-11-02):
- Step 0 code picks one `$SKILLS` dir by `tdd/`; the routing table and its test resolve each skill by name. Make the briefs resolve per name.
- The architecture-review row spawns a sub-agent, which the brief line forbids. ARCH-MODE's dispatch brief must say the reviewer walks the codebase itself.
- A resumable claim whose blocker reopened goes to skip, which writes nothing, so the stale claim stays. The skip row should release a resumable claim it can't drive.
