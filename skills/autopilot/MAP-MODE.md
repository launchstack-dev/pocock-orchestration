# Map mode — driving a wayfinder map

A map produces **decisions, not deliverables**. Its tickets are questions, and
`wayfinder` resolves one per session on purpose: each answer reshapes the map and
graduates fog into newly specifiable tickets.

So autopilot's job here is narrower than in a queue. It runs the tickets that
**gather** — research, prototypes, verifications — and brings the tickets that
**decide** to the user as a batch. A grilling ticket auto-answered is the one
failure mode that makes this whole thing worse than doing it by hand: it writes
a confident decision into `## Decisions so far`, where everything downstream
then trusts it.

## Read the map first

Load the map body before routing anything: `## Destination` bounds what is in
scope, `## Notes` carries the standing facts and any policy about what comes to
the user, and `## Decisions so far` says what is already settled. A map's Notes
can add a go-ahead requirement to this file, never remove one — when it says a
class of action needs go-ahead each time, that is binding.

Read the map at low resolution. Fetch a child ticket's full body only when you
route or drive it.

## HITL and AFK

`wayfinder` splits its ticket types by **who has to be present**, and that split
governs this file:

> Grilling (default) and Prototype are **HITL**. Research is **AFK**. Task is
> either. "A HITL ticket only resolves through that live exchange; the agent
> never stands in for the human's side of it (a grilling agent that answers its
> own questions has broken this)."

A HITL ticket can still have its **legwork** driven — what an agent may not do
is supply the human's half of the exchange or **resolve** the ticket. So
autopilot drives the preparation and stops at the answer.

## Route by type

| Type | Lane | Why |
|---|---|---|
| `wayfinder:research` | **Drive → resolve**, serial | AFK upstream: reading against primary sources, writing a cited file. Autopilot may resolve these outright. |
| `wayfinder:prototype` | **Drive the build → Decide** | HITL. Build the throwaway artifact on its own `prototype/<name>` branch, then hand it over: the question is "does this feel right", which only the user answers. Never resolve it. |
| `wayfinder:task` | **Drive → resolve** where you can actually do it, else hand over a checklist as **Decide**; **Go-ahead** if a trigger fires | Upstream: "the agent drives it alone **where it can** (AFK); otherwise it hands the human a precise checklist (HITL)." |
| `wayfinder:grilling` | **Decide** | The ticket exists to settle a question. `grilling` puts decisions to the user and waits. |

Two things follow that are easy to get wrong:

- **The test for `task` is capability, not permission.** Ask "can I actually
  perform this?" — not "does the ticket authorise it". Writing a test and
  running it, checking a behaviour, moving data you have access to: drive those.
  Work needing a human's hands — clicking an unfamiliar dashboard, signing up
  for a service, a physical device, credentials only they hold — is HITL, and
  what you produce is a **precise checklist**, not an attempt — the
  **checklist** job in [SKILL.md](SKILL.md)'s routing table.

  Escalation triggers sit on top and always win: a task you are perfectly
  capable of running still goes to **Go-ahead** when any trigger on
  [SKILL.md](SKILL.md)'s list fires. That list governs, not this pointer to it.
- **Preparing is not resolving.** Driving a prototype's build is preparation;
  writing the answer it was asked for is standing in for the user. The map's own
  `## Notes` shows the shape of the rule — merging a fix is never authorization
  to build or deploy.

## One ticket per session

`wayfinder`: "never resolve more than one ticket per session — with the
exception of research tickets." The rule exists because each resolution reshapes
the map, so a second resolution in the same window is reasoning against a map
that has already moved.

Autopilot honours it by **resolving one non-research ticket per run**. Research
tickets are the stated exception and may be resolved in the same run, but
serially (see the delegation budget in the main skill — parallel research
multiplies agents). After a non-research resolution, report and stop: the next
run recomputes the frontier against the updated map.

## Driving a gather ticket

Dispatch a fresh subagent per ticket, briefed with the map's Destination and
Notes, the ticket body, `$SKILLS`, and the evidence-supremacy and delegation-budget blocks from the
main skill's brief section — every brief carries both. It runs the job its type names — **research**
or **prototype**, as [SKILL.md](SKILL.md)'s routing table owns them, or for a
verification the repo's own test tooling — and returns the answer plus the
evidence behind it.

Each type leaves its evidence where `wayfinder` puts it, on a throwaway branch
out of main with a context pointer from the ticket: `research/<name>` for a
research ticket, `prototype/<name>` for a prototype.

## The gate map mode contributes

**Gather evidence**, the mode's gate in [SKILL.md](SKILL.md)'s **The gates**.
*Runner:* driver. *Evidence:* an **answer with its evidence** — the commands
run, the files read, the primary sources cited — on its branch, with the
context pointer on the ticket. *Miss:* an answer that is reasoning alone, or
evidence with no branch or pointer → **repair**.

A gather ticket runs **Frontier** and this gate, and neither **Suite** nor
**Review**: a `research/<name>` or `prototype/<name>` branch is throwaway and
never merges, so there is no diff to main for either to judge. That holds only
while `git status` is clean on main and main has no commit since the
pre-ticket commit; otherwise the ticket runs the whole list. A verification's
test output is this gate's evidence. A `task` whose work lands on main is a
diff, and runs the whole list. Every gate passed: a research or
task ticket goes to **advance** (below); a prototype goes to **decide**.

## Recording a resolution

Follow the map's own protocol, in this order:

1. Post the answer as a resolution comment on the ticket, opening with the
   triage disclaimer from [SKILL.md](SKILL.md)'s **Outcomes**, which every
   tracker comment carries
2. Close the ticket: the **advance** row of [SKILL.md](SKILL.md)'s
   **Outcomes**, which locally writes `Status: resolved`
3. Append a **context pointer** — a one-line gist plus the link — to the map's
   `## Decisions so far`
4. Graduate any fog the answer made specifiable: create the newly writable
   tickets, then wire their blocking edges in a second pass, and clear that
   patch from `## Not yet specified` so it lives only as its new ticket
5. Rule out of scope anything the answer put beyond the Destination, rather than
   resolving it on the route

Appending to `## Decisions so far` edits one shared file, so **serialize map
edits**: write the map once per resolution rather than batching several. Other
sessions may be editing the tracker concurrently, so re-read the map body
immediately before appending.

A **prototype** ticket posts no resolution comment and records nothing: the
artifact and its branch are the deliverable, and the answer is the user's to
give. Report the branch and what to look at, and leave the ticket open in the
**Decide** batch: the **decide** row, which releases the claim — label and
assignee both.

## Creating tickets is not deciding

Graduating fog writes new **questions**, which is mechanical and safe. Writing a
new `## Decisions so far` line for a question nobody answered is not. If driving
a gather ticket surfaces a decision, it becomes a new `wayfinder:grilling`
ticket in the **Decide** batch — never an answer.

## Batching the decisions

Present every `Decide` ticket in one `AskUserQuestion` round, each with a
recommended answer and one line of reasoning, so one sitting resolves many
tickets. Order them so prerequisites come first: a question whose answer depends
on another open question belongs to the next round, not this one.

Where a decision ticket needs a fact from the environment, find the fact first
and put it in the question. Facts are autopilot's job; the decision is the
user's.

## When the map is done

The map is finished when `## Not yet specified` is empty and the frontier holds
no decision tickets. That is a **hand-off, not a build**: report that the map has
cleared and that the route onward is `/to-spec`, which collapses the linked
decisions into a buildable plan, then `/to-tickets`. Looping a cleared map
straight into implementation throws that collapse away.
