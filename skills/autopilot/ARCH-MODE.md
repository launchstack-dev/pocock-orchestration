# Arch mode — producing a frontier

Queue mode and map mode both **route a frontier that already exists**. Arch mode
**produces** one. It is not a third row in [SKILL.md](SKILL.md) Step 2's route
table — that table routes tickets, and when arch mode starts there are none to
route. It runs upstream of the frontier, turns the candidates that clear its
gate into tickets, and hands those to queue mode.

```
  explore (Fable)  →  candidates  →  the gate  →  to-spec → to-tickets
                                          ↓
                                    Decide batch
```

The skill being wrapped, `improve-codebase-architecture`, does the expensive
half well and then stops at a question: step 1 explores, step 2 renders each
candidate as a card with a `Strong` / `Worth exploring` / `Speculative` badge,
and then asks *"Which of these would you like to explore?"* — one candidate, one
sitting, one grilling. For a candidate whose design question reality has already
answered, that is dispatch overhead, and dispatch overhead is what autopilot
exists to take.

## The review dispatch

`improve-codebase-architecture` carries `disable-model-invocation: true`, so it
cannot be invoked. Step 0 names five gated wrappers and states the rule for
them — a subagent **reads** the one it needs from `$SKILLS/<name>/SKILL.md` and
follows it. This skill is a sixth of the same kind, not one of the five, and it
is read the same way. Dispatch one fresh subagent on **Fable 5.1** (`model: fable`), the strongest
reader for a whole-codebase pass, while the driver stays on its own model. It
runs that skill's **steps 1 and 2 only, and stops before step 3.** Step 3 is the
grilling loop: it puts the design question to the user and edits `CONTEXT.md`
inline as answers crystallize, so an agent running it answers its own questions
and writes the result into the project's domain model. Same reason queue mode
takes `implement`'s closing two steps off its subagent, same correction: the
subagent stops, and what step 3 would have settled goes to the user.

The brief carries the evidence-supremacy and delegation-budget blocks from
[SKILL.md](SKILL.md)'s brief section, as every autopilot brief does, plus the
repo's `CONTEXT.md` and `docs/adr/`. The HTML report stays: written to the temp
directory exactly as step 2 specifies, its absolute path reported, so the user
can read the same candidates the gate read.

## The candidate schema

The gate reads fields, so the reviewer returns **structured data, not prose** —
one record per candidate, every field evidence the driver can re-check:

| Field | Read by |
|---|---|
| `files` — every file the candidate would touch | gates 5 and 6 |
| `problem` — the friction, in `CONTEXT.md`'s domain vocabulary | gate 6 |
| `solution` — what would change, including whether the seam is existing or new | gates 3 and 6 |
| `badge` — `Strong`, `Worth exploring` or `Speculative`, as rendered on the card | gate 1 |
| `deletion_test` — the verdict **and its reasoning** | gate 2 |
| `adapters` — which seam; how many sit at it today and where each one is; **and what a caller can observe differing between them** | gate 3 |
| `decisions_checked` — the recorded decisions touching `files` — ADRs, ticket comments, rationale docstrings — and whether the solution contradicts each | gate 4 |
| `tests` — per entry in `files`: the test file, and how many tests cross the interface the candidate changes versus reach past it | gate 5 |
| `source_claims` — any docstring or comment in `files` that the code disproves | no gate; a **Finding** |

Every row but the last is read by the gate beside it, and a field the reviewer
cannot fill is a **miss**, not a blank: a verdict with no reasoning fails gate 2
as a "no" does.

`source_claims` is the deliberate exception — it gates nothing and reports.
A reviewer reading a module closely is the cheapest chance anyone gets to notice
a rationale the code disproves, and there was nowhere to put that in the first
version of this schema. In this repo that omission would have dropped four such
findings in a single day.

## The gate

A candidate auto-approves only when **all six** hold. They are conjunctive: six
passes approve, and any single miss routes the candidate onward with the failing
gate named — to the **Decide** batch, except a **gate 6** miss, which goes to
**Go-ahead**. [SKILL.md](SKILL.md)'s Escalation triggers are unconditional:
*"Any of these puts a ticket in **Go-ahead**, whatever its type says"*, and
Go-ahead is *"the user, explicitly, per ticket"* while Decide is batched with a
recommended answer. Routing an auth or payments candidate into the batch would
turn an explicit per-item yes into one click. There is no gate that carries the others — in
particular a `Strong` badge is gate 1 alone and approves nothing by itself. A
candidate the driver cannot confidently place goes to **Decide** too: running
the review again is cheap, and a wrong approval is not.

1. **Badge is `Strong`.** *Evidence:* the badge on the candidate's own card,
   used as the skill writes it. *Miss:* `Worth exploring` or `Speculative`.
   The brief must say which question the badge answers — **how strong the
   evidence is**, not how ready the work is to start. A reviewer left to guess
   will answer readiness, and readiness is what gates 2 to 6 are for.
2. **The deletion test concentrates complexity, or the candidate is not about
   the module.** Step 1's existing test, quoted from the card: *"would deleting
   it concentrate complexity, or just move it?"* *Evidence:* a "yes,
   concentrates" **with the reasoning that reached it**. *Miss:* "just moves
   it", or a verdict asserted with no reasoning.

   The one exception, found by running this gate for real: a candidate whose
   subject is the **test surface** rather than the module. *"The interface is
   the test surface"* — where tests cross an inner function instead of the
   interface, the module is fine and deleting it concentrates nothing, so the
   deletion test answers "just moves" and means nothing. Such a candidate
   passes gate 2 on `deletion_test: n/a — test surface`, and only with the
   crossing counts named: how many tests cross the interface, how many reach
   past it.
3. **The seam is real, not hypothetical.** `/codebase-design`: *"One adapter
   means a hypothetical seam. Two adapters means a real one. Don't introduce a
   seam unless something actually varies across it."* *Evidence:* two or more
   existing adapters at the seam, each named by its file, **and what varies
   across it, named.** *Miss:* one adapter, none, a **new** seam proposed, or
   adapters that cannot be said to vary. A new seam is a hypothesis, and
   settling hypotheses is `/grilling`'s job, so it goes to Decide **however
   strong the badge.**

   The count is the proxy; the variance is the thing.
   `improve-codebase-architecture` compresses this principle to "one adapter =
   hypothetical seam, two = real" and drops the sentence that carries it —
   *"Don't introduce a seam unless something actually varies across it."* Two
   adapters differing in nothing a caller can see are one adapter written
   twice, and a gate that counts to two would wave them through.
4. **No recorded decision is overturned.** *Evidence:* the reviewer's own
   `decisions_checked` — which recorded decisions touch these `files`, and
   whether the solution contradicts any. **An unflagged card is not evidence.**
   `improve-codebase-architecture` tells its reviewer to surface a conflict
   *"only when the friction is real enough to warrant revisiting the ADR…
   Don't list every theoretical refactor an ADR forbids"*, so silence there
   means "not worth reopening", which is a different claim from "no conflict"
   — and the second is the one this gate needs. *Miss:* any contradiction —
   reopening a recorded decision is the user's call — or a source that exists
   and could not be read, because then the check never ran.
   **Decisions are not only ADRs.** This repo has none and still records
   decisions, in ticket comments and in docstrings that say why a thing is the
   way it is. Ask for a recorded decision *anywhere*.
   **A repo with no `docs/adr/` at all passes this gate.** Absent is not
   unreadable: `docs/agents/domain.md` is explicit that a missing glossary or
   ADR directory is proceeded past silently, and most repos have neither. Fail
   this gate on absence and arch mode approves nothing, anywhere, including in
   this repo.
5. **The affected modules are under test, through their interface.**
   A refactor with no safety net is not reversible in practice, whatever the
   diff looks like. *Evidence:* for **every** file in `files`, a named test
   file **and the count of tests crossing the interface the candidate changes**.
   *Miss:* any touched file with none — partial coverage is a miss, not a
   partial pass — or coverage that exists only past the interface.

   Line ranges answer "is this file covered", which is the wrong question. A
   file can be heavily covered and its interface barely exercised, and that gap
   is exactly what a deepening candidate moves. Counting by file alone passes
   such a candidate for a reason unrelated to whether it is safe.
6. **No escalation trigger fires.** *Evidence:* the problem and the solution
   checked against the **Escalation triggers** list in [SKILL.md](SKILL.md) —
   schema, auth, payments, published contracts, deploys, spend, a repo-stated
   policy. That list governs, not this pointer to it. The check reads `files`
   as well as `problem` and `solution`, because `SKILL.md` says to check *"the
   ticket body **and the diff it would touch**"* and the file list is the only
   proxy for that diff. *Miss:* any trigger — and the candidate goes to
   **Go-ahead**, not Decide. Escalation triggers sit on top of everything and
   always win.

### Why not a confidence score

The first sketch of this gate was *"over 80% confidence"*. A self-reported
confidence number is the model grading its own homework, and this repo has the
measurement: across the `review-debt` effort, **12 of 17 tickets needed a repair
after review, every one of them after the author's own verification had
passed.** A score asked at that moment would have read well above 80% on all 12.

A percentage also drifts — a model that knows 80% is the line has nothing
pushing back on 82%. Each of the six gates is instead a fact somebody can go and
check, so disagreeing about one is disagreeing about evidence, not a feeling.

**Gate 3 is the load-bearing one.** It is the difference between a refactor that
is *mechanical* — the design already settled by two real adapters — and one that
writes an unexamined architectural decision into a spec, where everything
downstream then trusts it. That is the failure mode [MAP-MODE.md](MAP-MODE.md)
already names for grilling tickets, appearing in the place it actually bites.

## What arch mode never does

- **It never runs `/grilling` on the user's behalf.** A candidate that needs
  grilling is handed over, never answered.
- **It never implements.** Its output is tickets; driving them is queue mode's
  job, under queue mode's rules — fresh implementer, commit, fresh reviewer.
- **It never writes an ADR.** An ADR records a decision; a rejection reason
  belongs to the user.
- **It never edits `CONTEXT.md`.** Step 3 does that inline during grilling, and
  arch mode does not run step 3.

## Hand-off to queue mode

An approved candidate goes through `to-spec`, then `to-tickets`. From there it
is an ordinary `ready-for-agent` queue and [QUEUE-MODE.md](QUEUE-MODE.md)'s
rules apply unchanged — including its spec-as-second-source rule, which is why
the spec is written rather than skipped past. Arch mode does not drive those
tickets: it reports them and stops, and the next run's frontier contains them.

## Reporting

One report at the end, in [SKILL.md](SKILL.md) Step 4's bucket shape:

- **Approved** — the candidate, all six gates with the evidence for each, and
  the ticket numbers `to-tickets` created
- **Decide** — the candidate, the gate it failed, and a recommended answer with
  one line of reasoning, presented in a single `AskUserQuestion` round
- **Go-ahead** — every candidate that missed gate 6, one per line with the
  trigger it fired, each asked separately. Never folded into the Decide round
- **Findings** — anything the review turned up contradicting a ticket, an ADR
  or `CONTEXT.md`
- The absolute path of the HTML report

Vocabulary throughout is `/codebase-design`'s — **module**, **interface**,
**depth**, **seam**, **adapter**, **leverage**, **locality** — in the report and
the tickets alike. A ticket that drifts hands its implementer a different design
from the one the gate approved.
