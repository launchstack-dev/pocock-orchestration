# 01 — ARCH-MODE.md: the gate and the routing

**What to build:** `skills/autopilot/ARCH-MODE.md`, the mode document. It is the
whole substance of arch mode; tickets 02 and 03 wire it in and exercise it.

## Parent

`.scratch/arch-mode/spec.md`

## What to build

A sibling to `QUEUE-MODE.md` and `MAP-MODE.md`, matching their voice and length
(~90–150 lines). It must cover:

- **Why this mode is upstream of the frontier.** Queue and map mode both route a
  frontier that exists; arch mode produces one. Say so explicitly — the natural
  misreading is that it is a third entry in `SKILL.md` Step 2's route table.
- **The review dispatch.** A fresh subagent on `model: fable` reads
  `$SKILLS/improve-codebase-architecture/SKILL.md` and runs its steps 1 and 2 —
  and **stops before step 3**, which is the grilling loop. Same shape as queue
  mode taking `implement`'s last two steps off its subagent, and worth the same
  one-line explanation of why.
- **The candidate schema.** The gate reads fields, so the reviewer returns
  structured data, not prose: files touched, problem, solution, badge, the
  deletion-test verdict *with its reasoning*, the adapter count at the seam and
  where each adapter is, any ADR the candidate contradicts, and the test files
  covering each touched file. Every field is evidence the gate can re-check.
- **The six gates**, verbatim from the spec, each with what counts as evidence
  and what a miss looks like.
- **The "why not a confidence score" argument**, compressed — the 12-of-17
  measurement is the load-bearing fact and must survive the compression.
- **What arch mode never does** — the four items in the spec.
- **The hand-off to queue mode.** Approved candidates go through `to-spec` then
  `to-tickets`; from there they are ordinary `ready-for-agent` tickets and queue
  mode's rules apply unchanged. Arch mode does not drive them.
- **Reporting**, in Step 4's bucket shape, including the HTML report path.

## Notes for the implementer

- `improve-codebase-architecture` carries `disable-model-invocation: true`, so it
  is **read from disk**, never invoked — the same precedent `SKILL.md` Step 0
  already establishes for the other gated wrappers. Do not write anything that
  implies autopilot can call it.
- Both modes' briefs carry the evidence-supremacy and delegation-budget blocks
  from `SKILL.md`. This one does too; say it once, do not restate the blocks.
- The vocabulary is `/codebase-design`'s — module, interface, depth, seam,
  adapter, leverage, locality. `improve-codebase-architecture` is emphatic about
  not drifting into "component", "service", "boundary". Hold that line.

**Blocked by:** None — can start immediately.

**Status:** open

- [ ] `skills/autopilot/ARCH-MODE.md` exists and covers all nine bullets above
- [ ] The six gates are stated with their evidence, and gate 3 is identified as
      the load-bearing one
- [ ] The reviewer's stop-before-step-3 rule is stated with its reason
- [ ] The candidate schema names every field the six gates need, and no field
      no gate reads
- [ ] Nothing in the file implies a gated skill can be model-invoked
- [ ] No architecture vocabulary outside `/codebase-design`'s set
