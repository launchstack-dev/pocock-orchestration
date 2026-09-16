# Queue mode — driving build work

A `ready-for-agent` queue is `to-tickets` output: tracer-bullet vertical slices,
each sized for one fresh window, each with acceptance criteria and blocking
edges. It is the purest dispatch case in the pipeline — the judgement was spent
upstream, in the grilling and the spec.

## Routing

Every ticket here is **Drive**, unless an escalation trigger from the main skill
fires on its body or its likely diff — then **Go-ahead**.

Two shapes are **Decide**, not Drive:

- **A ticket whose acceptance criteria are not checkable.** "Improve the
  onboarding copy" has no green. Park it as `ready-for-human` rather than
  guessing at done.
- **A ticket contradicting an ADR or the spec.** Surface the conflict; a ticket
  is not authority to overturn a recorded decision.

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

So the driver takes both steps off the subagent:

1. The subagent builds and stops, leaving the work **uncommitted**, and reports
   its evidence.
2. The driver verifies the evidence by re-running typecheck and the suite.
3. The driver **commits** — one commit, named for the ticket, so `landed`
   detection can see it later.
4. The driver dispatches the reviewer against the **pre-ticket commit** as the
   fixed point, which now resolves to a real diff.

That ordering is why the brief tells the subagent to skip `implement`'s last two
steps. Leaving them in produces a vacuous review, then a second commit of
already-committed work.

## Completion criterion

A queue ticket is done when **every** acceptance checkbox is met, the typecheck
passes, the full suite is green, and `code-review` reports no hard Standards
violation and no missing Spec requirement. Judgement-call smells are reported,
not blocking.

Tick the boxes on the issue as you verify them, so a parked ticket shows how far
it got and a resumed run does not redo settled work.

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
