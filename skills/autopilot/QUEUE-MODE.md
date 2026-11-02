# Queue mode — driving build work

A `ready-for-agent` queue is `to-tickets` output: tracer-bullet vertical slices,
each sized for one fresh window, each with acceptance criteria and blocking
edges. It is the purest dispatch case in the pipeline — the judgement was spent
upstream, in the grilling and the spec.

## Routing

Every ticket here is **Drive**, unless an escalation trigger from the main skill
fires on its body or its likely diff — then **Go-ahead**.

Two shapes leave Drive, each to its row of [SKILL.md](SKILL.md)'s **Outcomes**:

- **A ticket whose acceptance criteria are not checkable** → **park**.
  "Improve the onboarding copy" has no green, and saying what done means is the
  human's rewrite of the ticket, not a question with a recommended answer.
  Holding it as `ready-for-human` also stops every run re-routing it.
- **A ticket contradicting an ADR or the spec** → **Decide**. Surface the
  conflict as the question; a ticket is not authority to overturn a recorded
  decision.

## The spec is the second source

Each ticket names its spec under `## Parent`. Fetch it once per queue and hold
it: the ticket says what to build, the spec says why and what "right" means, and
`code-review`'s Spec axis reviews against it. Driving from the ticket alone
produces code that satisfies a checkbox and misses the point.

## Dispatch brief

The implementing subagent gets exactly this, and no more of your context:

- The ticket body verbatim — `## What to build`, `## Acceptance criteria`
- The spec body, or its issue reference
- `$SKILLS`, with the instruction to **read** `$SKILLS/implement/SKILL.md` and
  follow it **except its closing two steps** — the driver owns the review and
  the commit (see below) — and to **invoke** the `tdd` skill for the red-green
  loop
- The two blocks from [SKILL.md](SKILL.md)'s brief section — evidence
  supremacy and the delegation budget — verbatim
- The repo's `CONTEXT.md` and the ADRs touching this area, so test names and
  interfaces use the project's own vocabulary
- The seams the spec pre-agreed. `tdd` writes no test at an unconfirmed seam, so
  the brief carries them; where the spec names none, that is a **Decide**
- The demand: return the commands run and their real output, plus which
  acceptance criteria are met and how each was checked

## Who commits, and when the review runs

`implement` ends "use /code-review to review the work. Commit your work to the
current branch" — in that order. Run as written, the review diffs
`<fixed-point>...HEAD`, which is three-dot and so excludes uncommitted work:
the review reads an **empty diff** and passes vacuously. Upstream documents this
as unfixed.

So the driver takes both steps off the subagent: the subagent builds and stops,
leaving the work **uncommitted**, and the driver verifies, commits, then
dispatches the reviewer — the ordering in [SKILL.md](SKILL.md)'s **Drive**
step. That is why the brief tells the subagent to skip `implement`'s last two
steps: leaving them in produces a vacuous review, then a second commit of
already-committed work.

## The gate queue mode contributes

**Acceptance boxes**, the mode's gate in [SKILL.md](SKILL.md)'s **The gates**.
*Runner:* driver. *Evidence:* every acceptance checkbox ticked on the ticket,
each with how it was checked — the implementer's report says which, and the
driver confirms each against the repo. Ticking the boxes is this gate's verdict
record, so a parked ticket shows how far it got. *Miss:* any box unticked →
**repair**; a ticket with no acceptance boxes at all → **decide**.

## Ordering

Serial by default. Two frontier tickets may look independent and still collide
in the same files — a merge conflict costs more than the wall-clock saved.

Run tickets in parallel only when the user asks for it, and only for tickets
whose blast radius provably does not overlap.

`to-tickets` puts prefactoring first — "make the change easy, then make the easy
change" — but a blocking edge means "cannot start until", and prefactoring makes
a change *easy*, not possible. A prefactor ticket sharing the frontier with the
slices it eases is therefore legitimate, not a missing edge. Drive the frontier
as given. When an implementer reports back that a slice cannot be built until
unlanded prefactoring lands, that is a missing edge on real evidence: report it
under [SKILL.md](SKILL.md)'s **Findings**.
