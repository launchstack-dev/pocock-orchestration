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
cannot be invoked. As with every other gated wrapper in Step 0, a subagent
**reads** it from `$SKILLS/improve-codebase-architecture/SKILL.md` and follows
it. Dispatch one fresh subagent on **Fable 5.1** (`model: fable`), the strongest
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
| `adapters` — how many sit at the seam today, and where each one is | gate 3 |
| `adr_conflicts` — every ADR the card flags as contradicted | gate 4 |
| `tests` — the test files covering each entry in `files` | gate 5 |

No field is carried that no gate reads, and a field the reviewer cannot fill is
a **miss**, not a blank: a verdict with no reasoning fails gate 2 as a "no" does.

## The gate

A candidate auto-approves only when **all six** hold. They are conjunctive: six
passes approve, and any single miss routes the candidate to the **Decide** batch
with the failing gate named. There is no gate that carries the others — in
particular a `Strong` badge is gate 1 alone and approves nothing by itself. A
candidate the driver cannot confidently place goes to **Decide** too: running
the review again is cheap, and a wrong approval is not.

1. **Badge is `Strong`.** *Evidence:* the badge on the candidate's own card,
   used as the skill writes it. *Miss:* `Worth exploring` or `Speculative`.
2. **The deletion test concentrates complexity.** Step 1's existing test, quoted
   from the card: *"would deleting it concentrate complexity, or just move it?"*
   *Evidence:* a "yes, concentrates" **with the reasoning that reached it**.
   *Miss:* "just moves it", or a verdict asserted with no reasoning.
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
4. **No ADR conflict.** *Evidence:* the card flags no contradiction; the skill
   already requires candidates to flag them. *Miss:* any flagged ADR — reopening
   a recorded decision is the user's call — or a `docs/adr/` that exists and
   could not be read, because then the check never ran.
   **A repo with no `docs/adr/` at all passes this gate.** Absent is not
   unreadable: `docs/agents/domain.md` is explicit that a missing glossary or
   ADR directory is proceeded past silently, and most repos have neither. Fail
   this gate on absence and arch mode approves nothing, anywhere, including in
   this repo.
5. **The affected modules are under test.** A refactor with no safety net is not
   reversible in practice, whatever the diff looks like. *Evidence:* a named
   test file for **every** file in `files`. *Miss:* any touched file with none —
   partial coverage is a miss, not a partial pass.
6. **No escalation trigger fires.** *Evidence:* the problem and the solution
   checked against the **Escalation triggers** list in [SKILL.md](SKILL.md) —
   schema, auth, payments, published contracts, deploys, spend, a repo-stated
   policy. That list governs, not this pointer to it. *Miss:* any trigger;
   escalation triggers sit on top of everything and always win.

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
- **Findings** — anything the review turned up contradicting a ticket, an ADR
  or `CONTEXT.md`
- The absolute path of the HTML report

Vocabulary throughout is `/codebase-design`'s — **module**, **interface**,
**depth**, **seam**, **adapter**, **leverage**, **locality** — in the report and
the tickets alike. A ticket that drifts hands its implementer a different design
from the one the gate approved.
