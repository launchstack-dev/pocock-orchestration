---
name: autopilot
description: Drives the engineering pipeline unattended across every repo — runs the AFK-able tickets to green, batches the decisions, queues the irreversible ones.
argument-hint: "repo or map to drive, or nothing to survey everything"
disable-model-invocation: true
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, Agent, AskUserQuestion, Skill]
---

# Autopilot

Autopilot takes the **dispatch** — claiming the next unblocked ticket, giving
it a fresh window, running the tests, closing it, and doing it again — and
leaves the **decisions**: every question a ticket exists to ask goes to the
user.

## The substrate

The tracker is already a state machine, so autopilot adds no vocabulary:

- **Frontier** — every open ticket whose blocking edges are all closed, that
  nobody has claimed, and whose work has not already landed. Computed by
  `bin/frontier`, the single source of truth for what is workable.
- **Claimed** — the ticket has an **assignee**, or locally a
  `Status: claimed` line. That is the tracker's native claim, and `wayfinder`
  uses it ("assign it to yourself before any work"), so a claimed ticket belongs
  to whoever took it. Autopilot leaves it alone unless the claim carries its own
  `autopilot` marker (see **Drive**, and **Resuming**).
- **Held** — the ticket carries `ready-for-human`, `needs-info`,
  `needs-triage` or `wontfix`. Autopilot writes `ready-for-human` itself when it
  parks, so treating held as workable would loop it onto work it already handed
  over. Held tickets are reported and left.
- **Landed** — a commit names the ticket (`(ticket #16)`, `closes #16`) while the
  issue is still open: the work is done and the ticket was never closed. That is
  a **Decide** — close it? — never a Drive.
- **Parents are containers** — a spec or a map has children and is never itself
  implemented. `bin/frontier` excludes them.
- **`ready-for-human`** — the escalation sink that already means "requires human
  implementation". Parking a ticket here is how autopilot hands work back.
- **Closed** — done.

Ask it, per scope:

```bash
F=~/.claude/skills/autopilot/bin/frontier
"$F" --scan                 # every repo
"$F"                        # this repo's queue
"$F" --map 79               # one map
"$F" --local <feature>      # one feature
```

Those are the four scopes, exactly one per run. `--json` renders any of them
for the loop to read (`"$F" --scan --json`); it is a rendering, not a fifth
scope. `"$F" --help` has what each flag takes, its default, and the exit codes.

Run it from inside the repo it should read: `gh` resolves the repo from the
working directory. `--scan` handles that itself.

## Step 0 — Locate the tools

Resolve both paths once and reuse them; every later step and every subagent
brief needs them:

```bash
FRONTIER=~/.claude/skills/autopilot/bin/frontier
for d in ~/.claude/skills ~/.agents/skills; do [ -d "$d/tdd" ] && SKILLS="$d" && break; done
echo "SKILLS=$SKILLS"; "$FRONTIER" --help >/dev/null && echo "frontier ok"
```

The workflow skills — `to-spec`, `to-tickets`, `implement`, `triage`,
`wayfinder` — carry `disable-model-invocation` and so cannot be invoked: a
subagent **reads** the one it needs from `$SKILLS/<name>/SKILL.md` and follows
it. The primitives — `tdd`, `code-review`, `grilling`, `domain-modeling`,
`codebase-design`, `research`, `prototype`, `diagnosing-bugs` — are
model-invokable, so a subagent calls those through the Skill tool at full
fidelity.

## Step 1 — Survey

Run `$FRONTIER --scan` (add `--roots` if the user's repos live elsewhere). With
an argument naming a repo or map, scope to that instead.

Report the survey to the user before touching anything: per repo, the scope, the
workable count, and the ticket **types**. The survey is read-only, so it always
runs — even when the rest of the run stops at a gate.

Account for every ticket. A ticket that is claimed, landed or blocked is
reported as such, never quietly dropped: a frontier that hides why something is
missing is worse than no frontier.

**A dirty tree is not a reason to skip a repo.** `bin/frontier` reports the
uncommitted count beside every frontier, in text and as `dirty_files` (or
`dirty` per repo under `--scan`) in JSON. Report it to the user as context —
it is never a verdict, and no exit code turns on it. Uncommitted changes are
the normal state of a repo under development, and these skills exist to
upgrade repos.

**What keeps you out of someone else's session is the claim, not the dirt.**
A ticket another session holds is CLAIMED — an assignee on GitHub, a
`Status: claimed` line locally — and one whose work a commit already names is
LANDED. `frontier` withholds both from the frontier, so they are never handed
to you in the first place. Re-read the ticket immediately before each dispatch
(Step 3) so a claim taken since the survey is caught.

## Step 2 — Route the frontier

Every workable ticket gets exactly one route, by type and by risk. Read the
route table for the scope you are in:

- A `ready-for-agent` queue — build work from `to-tickets`: [QUEUE-MODE.md](QUEUE-MODE.md)
- A `wayfinder:*` map — decision work: [MAP-MODE.md](MAP-MODE.md)

Both modes land every ticket in one of three lanes:

| Lane | Meaning | Who acts |
|---|---|---|
| **Drive** | AFK-able: reversible, verifiable, no judgement left open | autopilot, now |
| **Decide** | the ticket exists to settle a question | the user, batched in the final report |
| **Go-ahead** | irreversible or spend-bearing | the user, explicitly, per ticket |

State the lane assignment for the whole frontier, with a one-line reason each,
**before** driving anything. A ticket you cannot confidently place goes to
**Decide** — the frontier is cheap to re-run, and a wrong Drive is not.

## Escalation triggers

Any of these puts a ticket in **Go-ahead**, whatever its type says. Check the
ticket body and the diff it would touch:

- Schema migrations, data deletion or backfills; anything a rerun corrupts
- Auth, permissions, tenancy or secrets
- Payments, billing, live keys, or real money
- Public API or published contract changes
- Production deploys, releases, store submissions, infrastructure provisioning
- Spend — builds, paid API calls, anything metered
- A repo-stated policy demanding it. The map's own `## Notes` is binding: when
  it says a class of action comes to the user each time, that governs.

When in doubt, escalate. The cost of a needless question is one line in a batch;
the cost of a wrong autonomous action is a production incident.

## Writing a dispatch brief

Every brief — implement, review, repair — carries the two blocks below and
passes the rubric before it is sent.

**Evidence supremacy.** The ticket is a hypothesis, and a wrong one often
enough that an agent must expect it. Of the tickets closed in this repo so far,
roughly half stated something false: a coercion that did not exist, a claim
procedure that contradicted another ticket, a motive overstated, a bug that
turned out unreachable. So it goes in the brief as an instruction, not a hope:

> This brief and the ticket are a strong starting hypothesis, not an infallible
> description. The repo, its tests, the tool output and the primary sources
> outrank anything asserted here about current state. Where they conflict,
> report the conflict as a finding — prominently — rather than working around
> it quietly. The constraints and safety rules stay binding regardless.

**The rubric.** Before sending, read the brief back and check it:

- **One end state**, stated as a condition someone else could check.
- **Evidence named** — which command, which output, proves it.
- **No contradiction** between what the ticket asks and what the brief forbids;
  if there is one, that is the finding, and it goes to the user before any
  agent is dispatched.
- **No over-prescription.** Constraints and outcomes are yours to set; *how* to
  reach them is the agent's. A brief that dictates the implementation has
  spent the fresh window on nothing.
- **Traps named.** `CLAUDE.md` records what has already fooled someone here.
  A brief that omits the relevant ones re-buys a lesson already paid for.

## The delegation budget

Two of the primitives autopilot leans on re-fire: the `research` skill dispatches
a general-purpose agent that holds the Agent tool along with the same
instructions, so it dispatches again (one task measured ~450k tokens across
three overlapping runs), and `code-review`'s two sub-agent prompts do not forbid
delegation (one report reached fifty-plus agents). Upstream's own guidance is
"if you run this unattended, watch the agent count" — so autopilot budgets it.

**Every dispatch brief ends with this line, verbatim:**

> Perform this work directly. Do not spawn additional agents, and do not invoke
> any skill that dispatches its own sub-agents unless this brief names it; if a
> step seems to need that, report back instead.

Then hold the budget:

- **One agent in flight per ticket.** The implementer, then the reviewer, one
  ticket at a time. Serial dispatch is what makes the count knowable.
- **A ticket's ceiling is 4 agents** — the implementer, the reviewer, and the
  two axis agents `code-review` dispatches — plus at most one repair agent. The
  brief line above names `code-review` as the reviewer's allowed exception, so
  its agents are budgeted rather than forbidden. A ticket that wants more has
  found something the driver should report, not route around.
- **Count them, sub-agents included.** Keep a running total in the report.
  Crossing **12 agents** in one run halts it: that is roughly three tickets'
  worth, and beyond it the arithmetic has stopped being arithmetic.

Research tickets are the one type `wayfinder` lets run outside one-per-session,
and they are also the type that re-fires — so drive them **serially**, one
agent at a time.

## Step 3 — Drive

Work one ticket at a time, recomputing the frontier after each so newly
unblocked tickets appear. Per ticket:

1. **Claim, with your name on it.** Re-read the ticket first: if it gained an
   assignee or a held label since the survey, someone beat you to it — leave it
   and take the next one. Then claim it before any work:

   ```bash
   gh issue edit <n> --add-assignee @me --add-label autopilot
   ```

   Locally, write `Status: claimed (autopilot)`.

   The **`autopilot` label is the load-bearing half**. You assign the same
   account the user does, so an assignee alone cannot say who holds a ticket —
   and a claim nobody can attribute is a claim nobody can safely release. The
   label is what lets a later run tell its own abandoned claim from work the
   user is holding.

   Remove it when you let go: on close, on park, and before reporting.
2. **Dispatch a fresh subagent.** The fresh window *is* the `/clear` between
   tickets that the pipeline expects, and each ticket is sized to fit one. The
   brief carries: the ticket body, `$SKILLS`, the skills to read, the repo's
   `CONTEXT.md` and relevant ADRs, the **delegation budget** line, and the
   demand to return **evidence** — the commands run and their real output. It
   builds and stops, leaving the work uncommitted; the driver owns the commit
   and the review.
3. **Verify the evidence yourself.** Re-run typecheck and the test suite in the
   repo. A subagent's claim of success is a claim; the run is the fact. A ticket
   advances on output you have seen.
4. **Commit, then review.** Commit the work as one commit naming the ticket, so
   `landed` detection can see it later. Then dispatch a second, fresh subagent —
   never the one that wrote the code — to invoke `code-review` against the
   pre-ticket commit as the fixed point. Committing first is what gives that
   review a real diff: `code-review` is three-dot and so ignores uncommitted
   work, which is why a pre-commit review passes vacuously.
5. **Close or park.** Review-clean: close the ticket and note it. Otherwise one
   repair attempt by a fresh agent, amending the commit; still not green,
   **park** as `ready-for-human` and stop working that ticket. The park comment
   uses the **same structure as** an agent brief
   (`$SKILLS/triage/AGENT-BRIEF.md`), carries the evidence, and notes why this
   one can't be delegated — judgment calls, external access, design decisions,
   manual testing.

Each dispatch starts clean, working from the ticket alone.

**The triage disclaimer opens every comment autopilot posts to a tracker**, on
a claim, a close and a park alike — a park applies a triage state role, so
autopilot's tracker writes are triage writes. Verbatim, per
`$SKILLS/triage/SKILL.md`:

```
> *This was generated by AI during triage.*
```

## Circuit breakers

Halt the run and report when any trips:

- **Two attempts, one ticket** — park it and move on; a third variant without
  new information is not a new attempt.
- **Three consecutive parks** — stop dispatching. Something upstream is wrong
  (a stale spec, a broken suite, a bad assumption) and more agents will not
  find it. Re-read the goal and report.
- **Twelve agents in one run** — the delegation budget is spent. Halt and report
  the count alongside what landed.
- **A red suite before you start** — the baseline must be green, or "green"
  means nothing afterwards. Report and stop.
- **A ticket claimed out from under you** — re-read before each dispatch; a new
  assignee means another session owns it now.

## Step 4 — Report and batch

One report, at the end:

- **Landed** — ticket, commit, the test evidence
- **Parked** — ticket, what failed, the evidence, what you tried
- **Decide** — every decision ticket, as one batched `AskUserQuestion` set, each
  with your recommended answer and its one-line reasoning, so a round of
  answers resolves many tickets in one sitting
- **Go-ahead** — the irreversible queue, each with what it would do and the
  exact command, awaiting an explicit yes per item
- **Frontier now** — what the next run would pick up
- **Findings** — what the run learned about its own inputs: a conflict an agent
  reported under evidence supremacy, a ticket that stated something false, a
  missing edge an implementer hit, a judgement-call smell `code-review` raised.
  A parked ticket is work waiting for a human; a finding is an observation
  waiting for nobody — it is recorded, not assigned.

A run is complete when every workable ticket sits in exactly one of the five
ticket buckets; findings are not tickets and sit outside that count.

## Resuming

State lives in the tracker, not in context, so autopilot is resumable by
construction: re-running recomputes the frontier and continues. A long run that
exhausts its window is expected — report what landed and the user re-invokes.

A run that ends mid-ticket leaves a claim behind. `bin/frontier` marks those
`CLAIMED … claimed by an earlier autopilot run — resumable`, which is the only
kind of claim you may take back, and even then not silently:

- **Resume it** only after checking the ticket is genuinely idle — no
  uncommitted work in the tree, nothing landed for it. Say in the report that
  you resumed an earlier claim and on what evidence.
- **A claim without the marker is the user's.** Leave it, whatever the assignee
  says.
- **Unsure whether it is idle? Report it instead.** A stale claim left alone
  costs one line in the report; taking a live one costs a collision.
