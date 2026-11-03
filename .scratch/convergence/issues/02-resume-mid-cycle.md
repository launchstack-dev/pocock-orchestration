# 02 — A resumed run continues a ticket mid-cycle

**What to build:** close the two resume gaps that ticket 01's third review found.

## Parent

`.scratch/convergence/issues/01-cycles-not-agents.md` (see its `## Comments`, findings (d) and (e))

## What to build

- **(d) LANDED hides an in-flight cycle (GitHub).** `bin/frontier` ranks LANDED above CLAIMED (`classify`, around line 1437). A ticket carrying the `autopilot` marker whose ticket commit is already on HEAD reads as `LANDED — close it?` while its cycles are still unfinished. Rule: for a ticket that carries the autopilot marker and is still assigned, CLAIMED (resumable) wins over LANDED. The note should say a commit exists, so that the driver's Resuming step reads the verdict record. A LANDED ticket with no autopilot marker keeps today's behaviour. Test it through `classify`, alongside the existing tests.
- **(e) A resume re-runs the missed gate instead of repairing.** In SKILL.md's Resuming and the cycle rule, state that a resumed run whose verdict record ends in a miss dispatches that miss's repair, and does not re-run the gate.
- **Smell carried from review:** state when `k` increments. It starts at 0 and increments when a repair is dispatched, and the record is written at that moment.

## Notes

- The repo's `CLAUDE.md` says every regression here has been fail-open. The frontier change must not make another session's claim, or the user's claim, resumable. `mine` still decides that.
- After a resume, Resuming's idle check and the verdict record decide whether the ticket advances (all gates passed → the close question) or continues cycling.

**Blocked by:** none

**Status:** ready-for-agent

- [ ] `classify`: an autopilot-marked, assigned ticket whose commit has landed reads CLAIMED (resumable), with the landed commit noted. An unmarked one still reads LANDED. Both tested, and shown failing once
- [ ] Resuming: a record ending in a miss dispatches its repair; it does not re-run the gate
- [ ] When `k` increments is stated
- [ ] Full suite green, ruff clean on `bin/frontier` and the tests
