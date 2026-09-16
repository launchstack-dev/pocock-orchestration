# pocock-orchestration

A global `/autopilot` skill that drives Matt Pocock's engineering skills across
every repo, instead of one ticket per session by hand.

## Why this exists

The suite ships 26 skills and no orchestrator, and that is deliberate: 14 of
them carry `disable-model-invocation: true`, so `to-spec`, `to-tickets`,
`implement`, `triage` and `wayfinder` run only when a human types them. The
split is clean and worth preserving:

- **Primitives** are model-invokable — `grilling`, `tdd`, `code-review`,
  `domain-modeling`, `codebase-design`, `research`, `prototype`,
  `diagnosing-bugs`. Agents run these.
- **Workflow wrappers** are gated. Humans steer these.

Gating the wrappers is right for the **decisions** and pure overhead for the
**dispatch**. Autopilot takes the dispatch and leaves the decisions.

## What it does

```bash
/autopilot                # survey every configured repo, then drive
/autopilot yard-crm       # scope to one repo
/autopilot --map 79       # scope to one wayfinder map
```

Every workable ticket lands in exactly one lane:

| Lane | Meaning | Who acts |
|---|---|---|
| **Drive** | AFK-able: reversible, verifiable, no judgement left open | autopilot, now |
| **Decide** | the ticket exists to settle a question | you, batched into one sitting |
| **Go-ahead** | irreversible or spend-bearing | you, explicitly, per ticket |

Routing comes from vocabulary the tracker already has. `wayfinder:research`
drives in parallel (wayfinder itself exempts research from one-per-session);
`wayfinder:prototype` drives on its own throwaway branch; `wayfinder:task`
drives when reversible and escalates when not; `wayfinder:grilling` always goes
to you, because a decision ticket auto-answered writes a confident wrong line
into `## Decisions so far` that everything downstream then trusts.
`ready-for-human` is the escalation sink — it already means "requires human
implementation", so parking a ticket there needs no new concepts.

## Guardrails

- **It never races you.** A claim is an **assignee** on GitHub or a
  `Status: claimed` line locally — the same signals `wayfinder` uses — and a
  claimed ticket is left alone. The ticket is re-read immediately before
  dispatch in case it was taken since, and a repo with a **dirty tree** has a
  session mid-ticket. `--scan` skips such a repo with the reason reported; a run
  scoped to one repo refuses outright with exit `5`, which `--allow-dirty`
  downgrades to the same warning. Autopilot's own claim — a `Status:` line and a
  note appended under `## Comments`, both in a tracked `.scratch/` file — is the
  only dirt exempt from that gate, so a hand-edited ticket body blocks like any
  other work in flight.
- **Its own claims carry its name.** Autopilot assigns the same account you do,
  so an assignee alone cannot say who holds a ticket. Claims also get an
  `autopilot` label (`Status: claimed (autopilot)` locally), which is the only
  thing that lets a later run tell its own abandoned claim — resumable, and only
  after checking the ticket is idle — from work you are holding. An unmarked
  claim is always yours.
- **Parked work stays parked.** Autopilot writes `ready-for-human` when it hands
  a ticket back, so `HELD` tickets are reported and left rather than picked back
  up in a loop.
- **It notices work that already landed.** A commit naming an open ticket
  (`(ticket #16)`, `closes #16`) means the work is done and the ticket was never
  closed. That is a question to you, never something to build again.
- **Both kinds of blocking edge are read.** A ticket can declare its blockers as
  a `## Blocked by` section or as native GitHub dependencies; reading only the
  text fails **open**, because a natively-wired repo has no section and the whole
  dependency graph silently evaporates. Both sources are unioned, and an edge
  naming an issue that can't be seen counts as unmet.
- **The agent count is budgeted.** Two of the primitives autopilot leans on
  re-fire — `research` dispatches an agent holding the Agent tool plus the same
  instructions, and `code-review`'s sub-agent prompts don't forbid delegation.
  Every dispatch brief forbids further delegation, dispatch is serial, and
  crossing 12 agents in a run halts it.
- **HITL tickets are prepared, never answered.** `wayfinder` marks grilling and
  prototype tickets HITL: "the agent never stands in for the human's side of
  it." Autopilot builds a prototype's artifact and then hands it over — the
  answer is yours.
- A subagent's claim of success is a claim; the driver re-runs typecheck and the
  suite itself. Tickets advance on output that has been seen.
- The agent that wrote the code never reviews it — `code-review` runs as a
  separate fresh subagent, **after** the commit, because a three-dot diff
  ignores uncommitted work and a pre-commit review passes vacuously.
- Two attempts per ticket, then park with the evidence. A third variant without
  new information is not a new attempt.
- Three consecutive parks halts the run: something upstream is wrong and more
  agents will not find it.
- A red baseline suite stops the run.
- Schema, auth, payments, public API, deploys, releases and spend always
  escalate. A map's `## Notes` can add a go-ahead requirement but never remove
  one — the Notes are agent-written, so they are not a licence to act.

## Layout

```
skills/autopilot/
├── SKILL.md         steps, lanes, escalation triggers, delegation budget, breakers
├── QUEUE-MODE.md    driving a ready-for-agent queue (build work)
├── MAP-MODE.md      driving a wayfinder map (decision work, HITL/AFK split)
└── bin/frontier     deterministic frontier computation
tests/              pytest over the status precedence and edge parsing
```

Run the tests with `python3 -m pytest -q` from the repo root.

`bin/frontier` is the single source of truth for what is workable — the frontier
is computed, never inferred by reading issues and reasoning about order. It
handles GitHub and local-markdown trackers, excludes parents (a spec or map has
children and is never itself implemented), and assigns each ticket to exactly
one scope so counts are work and not memberships.

Every ticket lands in exactly one status, so none disappears without a reason:

| Status | Meaning |
|---|---|
| `FRONTIER` | workable now |
| `LANDED` | a commit names it but it is still open — close it? |
| `CLAIMED` | an assignee, or a local `Status: claimed`; says whether the claim is autopilot's own and resumable, or yours and untouchable |
| `HELD` | `ready-for-human`, `needs-info`, `needs-triage` or `wontfix` — parked for a person |
| `BLOCKED` | waiting on edges, which it names |

Exit codes: `0` frontier non-empty · `2` usage error · `3` nothing workable ·
`4` tracker unreadable · `5` working tree dirty.

```bash
frontier --scan              # every configured repo under ~/Projects
frontier                     # this repo's ready-for-agent queue
frontier --map 79            # one wayfinder map
frontier --local <feature>   # .scratch/<feature> markdown tracker
frontier --scan --json       # structured
frontier --local x --allow-dirty   # drive anyway; the dirt is yours
```

Repos are discovered by the setup skill's own output, `docs/agents/issue-tracker.md`.

## Install

```bash
ln -sfn "$PWD/skills/autopilot" ~/.claude/skills/autopilot
```

Nothing here modifies the installed Pocock skills. They are hash-locked in
`~/.agents/.skill-lock.json`, so edits would be overwritten on update; the gated
ones are read from disk at runtime instead.

## Prerequisite

Each repo needs `/setup-matt-pocock-skills` run once, and the five canonical
triage labels present:

```bash
for l in needs-triage needs-info ready-for-agent ready-for-human wontfix; do
  gh label create "$l" 2>/dev/null || true
done
```
