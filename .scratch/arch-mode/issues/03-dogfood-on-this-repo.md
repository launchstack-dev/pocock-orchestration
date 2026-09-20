# 03 — Dogfood arch mode on this repo

**What to build:** a real run of arch mode against `pocock-orchestration`
itself, and the fixes to `ARCH-MODE.md` that the run earns.

## Parent

`.scratch/arch-mode/spec.md`

## Why this ticket exists

`MAP-MODE.md` has never been executed. Every verified path in this repo is queue
mode against a local tracker, so map mode's routing is prose that has been
reviewed but never run. Shipping a second unexercised mode doubles that debt at
the moment it is cheapest to avoid.

This repo is a fair subject: `bin/frontier` is ~1,570 lines with a real test
suite, a `Tracker` hierarchy with two implementations, and a `Scope` hierarchy
with three — so gate 3's adapter count has genuine material to read.

## What to build

1. Run arch mode as `ARCH-MODE.md` specifies, scoped to this repo. Do not
   shortcut the dispatch: the review is a fresh subagent on Fable, returning the
   documented schema.
2. Record the **run itself** — not just its output — in this ticket's
   `## Comments`: every candidate, the badge, each of the six gates with the
   evidence the reviewer supplied, and the lane it landed in.
3. Where a gate could not be evaluated from the schema, that is a **defect in the
   schema**, not a judgement call to make on the spot. Fix `ARCH-MODE.md` and say
   what was missing.
4. Do **not** run `to-spec` or `to-tickets` on the output. This run exists to
   exercise the gate, and creating a second live ticket set mid-effort muddies
   the tracker. Report what *would* have been approved.

## Notes for the implementer

`CLAUDE.md`: *"Never mark a task complete without proving it works."* The proof
here is the evidence table, not a statement that the run went fine. A candidate
that passed all six gates with thin evidence is a finding about the gate.

Stay inside this repo. The review reads this repo's own source; it does not scan
`~/Projects` or touch any other checkout.

**Blocked by:** 01, 02

**Status:** open

- [ ] Arch mode ran end to end against this repo, review dispatched as documented
- [ ] Every candidate is recorded with its badge, all six gate verdicts, and the
      evidence for each
- [ ] Any gate that could not be evaluated from the schema is fixed in
      `ARCH-MODE.md`, with the gap named
- [ ] No tickets were created and `to-spec`/`to-tickets` were not run
- [ ] The HTML report path is reported and the file is outside the repo
