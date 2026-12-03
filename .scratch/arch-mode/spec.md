# Spec — Arch mode: autopilot for `improve-codebase-architecture`

Status: wontfix

## The problem

`/improve-codebase-architecture` does the expensive half well and then stops at
a question. Step 1 explores, step 2 renders every candidate as a card with a
`Strong` / `Worth exploring` / `Speculative` badge, and then it asks *"Which of
these would you like to explore?"* — one candidate, one sitting, one grilling.

For a candidate whose design question reality has already answered, that
question is pure dispatch overhead. That is the thing autopilot exists to take.

## What arch mode is

A third autopilot mode that runs the architecture review unattended, routes each
candidate through a gate, and turns the ones that pass into tickets — leaving
the rest as a single batched decision.

It is **not** a third route in `SKILL.md` Step 2. Queue mode and map mode both
start from a frontier of tickets that already exist. Arch mode *produces*
tickets: it runs upstream of the frontier and hands its output to queue mode,
which drives it with the review and commit discipline already specified there.

```
  explore (Fable)  →  candidates  →  the gate  →  to-spec → to-tickets
                                          ↓
                                    Decide batch
```

## The gate

A candidate auto-approves only when **all six** hold. Any miss routes it to the
Decide batch with the failing gate named.

1. **Badge is `Strong`.** The skill's own three-level scale, used as written.
2. **The deletion test concentrates complexity.** Step 1's existing test, quoted
   from the candidate's own card: "would deleting it concentrate complexity, or
   just move it?" A "yes, concentrates" is the signal.
3. **The seam is real, not hypothetical.** `/codebase-design`: *"one adapter =
   hypothetical seam, two = real."* A candidate deepening around a seam with two
   or more existing adapters is describing a shape reality already chose. A
   candidate proposing a **new** seam is a hypothesis, and settling hypotheses is
   what `/grilling` is for — it goes to Decide however strong the badge.
4. **No ADR conflict.** `docs/adr/` is readable; the skill already requires
   candidates to flag contradictions. A flagged candidate goes to Decide, because
   reopening a recorded decision is the user's call.
5. **The affected modules are under test.** A refactor with no safety net is not
   reversible in practice, whatever the diff looks like. Name the test files
   covering each file the candidate touches; none found is a Decide.
6. **No escalation trigger fires** — `SKILL.md`'s existing list: schema, auth,
   payments, public API, deploys, spend.

### Why not a confidence score

The user's first sketch gated on *"over 80% confidence."* A self-reported
confidence number is the model grading its own homework, and this repo has the
measurement: across the `review-debt` effort, **12 of 17 tickets needed a repair
after review, every one of them after the author's own verification had
passed.** A confidence score asked at that moment would have read well above 80%
on all twelve.

A percentage also drifts. A model that knows 80% is the approval line has
nothing pushing back on 82%. Each of the six gates above is instead a fact
somebody can go and check, and a disagreement about one of them is a disagreement
about evidence rather than about a feeling.

Gate 3 is the load-bearing one. It is the difference between a refactor that is
**mechanical** — the design settled by two real adapters — and one that writes an
unexamined architectural decision into a spec, where everything downstream then
trusts it. That is the failure mode `MAP-MODE.md` already names for grilling
tickets, appearing in the place it actually bites.

## The review agent

Step 1's exploration runs as a fresh subagent on **Fable 5.1**
(`model: fable`), the strongest reader for a whole-codebase pass, while the
driver stays on its own model. It carries the evidence-supremacy and
delegation-budget blocks like every other autopilot brief, and it returns the
candidate list as **structured data** — the gate needs to read fields, not prose.

The HTML report stays. It is written to the temp dir exactly as the skill
specifies, and the run reports its path, so the user can read the same
candidates the gate read.

## What arch mode never does

- **It never runs `/grilling` on the user's behalf.** A candidate that needs
  grilling is handed over, never answered.
- **It never implements.** Its output is tickets. Driving them is queue mode's
  job, under queue mode's rules — fresh implementer, commit, then a fresh
  reviewer.
- **It never writes an ADR.** An ADR records a decision; a rejection reason
  belongs to the user.
- **It never edits `CONTEXT.md`.** The skill's step 3 does that inline during
  grilling, and arch mode does not run step 3.

## Reporting

One report at the end, in `SKILL.md` Step 4's existing bucket shape:

- **Approved** — candidate, the six gates with the evidence for each, and the
  ticket numbers `to-tickets` created
- **Decide** — candidate, the gate it failed, and a recommended answer with one
  line of reasoning, presented in a single `AskUserQuestion` round
- **Findings** — anything the review turned up that contradicts a ticket, an ADR
  or `CONTEXT.md`
- The HTML report path

## Acceptance

- `/autopilot --arch [repo]` runs the review, gates the candidates, and creates
  tickets for those that pass, without stopping to ask which candidate to explore
- A candidate failing any gate is never converted; it appears in the Decide batch
  naming the gate it failed
- A candidate proposing a new seam never auto-approves, whatever its badge
- Nothing under `~/.agents/skills` or `~/.claude/skills` outside this repo's own
  symlinked `autopilot/` directory is modified

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Comments

- 2026-12-03, triage:
  > *This was generated by AI during triage.*

  wontfix (superseded): this targets the previous engine (`bin/frontier`, QUEUE-MODE, `--arch`, the Drive loop), which commit 4b43dfc deleted when autopilot became a thin sequencer. Nothing here was rejected; the code it describes no longer exists.
