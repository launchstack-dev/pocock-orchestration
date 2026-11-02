# pocock-orchestration

A global `/autopilot` skill that drives Matt Pocock's engineering skills across
every repo, instead of one ticket per session by hand.

## Why this exists

The suite ships 26 skills and no orchestrator, and that is deliberate: 14 of
them carry `disable-model-invocation: true`, so `to-spec`, `to-tickets`,
`implement`, `triage` and `wayfinder` run only when a human types them. The
split is clean and worth preserving:

- **Primitives** like `tdd`, `code-review` and `research` are model-invokable.
  Agents run these; `skills/autopilot/SKILL.md` names the set it leans on.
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

Routing comes from vocabulary the tracker already has. `wayfinder:research` is
the one type that may resolve more than once in a run (wayfinder itself exempts
research from one-per-session), and it still drives serially, one agent at a
time; `wayfinder:prototype` drives on its own throwaway branch;
`wayfinder:task` drives when reversible and escalates when not;
`wayfinder:grilling` always goes to you, because a decision ticket
auto-answered is the failure mode that makes the whole thing worse than doing
it by hand. `ready-for-human` is the escalation sink — it already means
"requires human implementation", so parking a ticket there needs no new
concepts.

## Commands

`/autopilot` is the only thing you type. It runs `bin/frontier` to decide what
is workable, then drives.

| You type | Scope | Mode |
|---|---|---|
| `/autopilot` | every repo under the scan roots | survey, then drive repo by repo |
| `/autopilot <repo>` | one repo | queue or map, whichever that repo has |
| `/autopilot --map <N>` | one wayfinder map | [MAP-MODE.md](skills/autopilot/MAP-MODE.md) |

`bin/frontier` is also useful on its own — it is read-only and answers "what
could be worked right now" without starting anything:

| Command | Answers |
|---|---|
| `frontier --scan` | every configured repo, grouped by scope |
| `frontier --scan --roots ~/work,~/oss` | the same, somewhere other than `~/Projects` |
| `frontier --label ready-for-agent` | this repo's GitHub queue (the default label) |
| `frontier --map 79` | the open children of wayfinder map issue 79 |
| `frontier --local <feature>` | the markdown tracker in `.scratch/<feature>/` |
| `frontier --json` | any of the above as JSON, for a driver rather than a reader |

Exit codes are the machine answer, and **3 is not an error**:

| Code | Meaning |
|---|---|
| `0` | the frontier is non-empty |
| `2` | usage error |
| `3` | nothing workable — everything is claimed, blocked, held or landed |
| `4` | the tracker could not be read |

## Paths

```
~/.claude/skills/autopilot          symlink to skills/autopilot in this repo
~/.agents/skills/                   the 26 Pocock skills, hash-locked
~/.agents/.skill-lock.json          the lock — never edit; updates overwrite it
<repo>/docs/agents/issue-tracker.md how autopilot discovers a repo's tracker
<repo>/.scratch/<feature>/          local markdown tracker: spec.md + issues/
<repo>/docs/adr/                    decisions arch mode will not re-litigate
$TMPDIR/architecture-review-*.html  arch mode's report, never in the repo
```

A repo is "configured" when it has `docs/agents/issue-tracker.md`. That file is
written by `/setup-matt-pocock-skills`, so discovery uses the setup skill's own
output rather than a list this repo maintains.

## How the modes map to the skills

The canonical pipeline is `grill-with-docs → to-spec → to-tickets → implement →
code-review`, with a fresh window per ticket. Autopilot does not replace any of
it — each mode picks up where a gated wrapper left off:

| Mode | Picks up after | Drives with | Hands back to |
|---|---|---|---|
| [ARCH-MODE](skills/autopilot/ARCH-MODE.md) † | — (it starts a pipeline) | `improve-codebase-architecture` steps 1–2 | `to-spec`, then `to-tickets` |
| [QUEUE-MODE](skills/autopilot/QUEUE-MODE.md) | `to-tickets` | `implement` + `tdd`, then `code-review` | you, for anything it parks |
| [MAP-MODE](skills/autopilot/MAP-MODE.md) | `wayfinder` | `research`, `prototype`, `wizard` | `to-spec` when the map clears |

† **Arch mode is written but not yet wired.** There is no `--arch` flag: the
document is complete and its gate has been dry-run against this repo, but the
entry point is still open work. Queue mode and map mode are reachable today.

Map mode has also **never been executed** — every verified path is queue mode
against a local markdown tracker. Point it at a live map and you are the first.

The 26 skills split two ways, and autopilot respects the split rather than
working around it:

- **Primitives** — `tdd`, `code-review`, `grilling`, `domain-modeling`,
  `codebase-design`, `research`, `prototype`, `diagnosing-bugs`, `wizard`,
  `writing-for-agents`, `resolving-merge-conflicts`, `find-skills`. Model-invokable,
  so a subagent calls these through the Skill tool.
- **Workflow wrappers** — `to-spec`, `to-tickets`, `implement`, `triage`,
  `wayfinder`, `grill-with-docs`, `handoff`, `improve-codebase-architecture` and
  the rest carry `disable-model-invocation: true`. They **cannot** be invoked, so
  a subagent **reads** the one it needs from `$SKILLS/<name>/SKILL.md` and follows
  it. Nothing here patches a skill to remove that flag.

Two wrappers get their closing steps taken off the subagent, for the same
reason each time — the driver owns what happens after the build:

- `implement` ends "review, then commit", in that order. Run as written the
  review diffs `<fixed-point>...HEAD`, which is three-dot and so **excludes
  uncommitted work**: the review reads an empty diff and passes vacuously. So the
  subagent stops before those two steps, and the driver commits, *then* dispatches
  a fresh reviewer.
- `improve-codebase-architecture`'s step 3 is the grilling loop, which puts the
  design question to the user and edits `CONTEXT.md` as answers crystallize. An
  agent running it answers its own questions, so arch mode stops after step 2.

Two primitives re-fire and are why the agent count is budgeted: `research`
dispatches an agent holding the Agent tool plus the same instructions, and
`code-review`'s sub-agent prompts do not forbid delegation.

## Guardrails

- **It never races you.** A claim is an **assignee** on GitHub or a
  `Status: claimed` line locally — the same signals `wayfinder` uses — and a
  claimed ticket is left alone. So is one a commit already names (LANDED): the
  work has landed even if the ticket is still open. The ticket is re-read
  immediately before dispatch in case it was taken since. Those signals are the
  whole of the protection, and they are the ones that mean what they say. A
  **dirty tree** is not one of them: uncommitted changes are the resting state
  of a repo under development, and these skills exist to upgrade repos, so
  `bin/frontier` reports the uncommitted count and carries on. It is
  information for you, not a verdict — no exit code turns on it.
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
  Every dispatch brief forbids further delegation except a skill the brief
  names (the reviewer's `code-review`, whose two agents are counted), dispatch
  is serial, and crossing 12 agents in a run halts it.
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
- Anything on the **Escalation triggers** list in
  [SKILL.md](skills/autopilot/SKILL.md) goes to you as a per-item Go-ahead. That
  list is the only copy; this line points at it rather than repeating it. A
  map's `## Notes` can add a go-ahead requirement but never remove one — the
  Notes are agent-written, so they are not a licence to act.
- Every outcome — advance (close), repair, park, decide, go-ahead, halt, skip —
  has one row in SKILL.md's **Outcomes** table naming its tracker write, its
  report bucket and what it ends. A local close writes `Status: resolved`, and
  every row that ends a ticket drops the `autopilot` marker; a release removes
  the `@me` assignee too.

## Layout

```
skills/autopilot/
├── SKILL.md         steps, lanes, escalation triggers, outcomes, budget, breakers
├── QUEUE-MODE.md    driving a ready-for-agent queue (build work)
├── MAP-MODE.md      driving a wayfinder map (decision work, HITL/AFK split)
├── ARCH-MODE.md     gating architecture candidates into tickets
└── bin/frontier     deterministic frontier computation
tests/              pytest over the status precedence and edge parsing
```

Run the tests with `python3 -m pytest -q` from the repo root.

`bin/frontier` computes the frontier, and is the single source of truth for what
is workable. It handles GitHub and local-markdown trackers, excludes parents (a
spec or map has children and is never itself implemented), and assigns each
ticket to exactly one scope so counts are work and not memberships.

Every ticket lands in exactly one status, so none disappears without a reason:

| Status | Meaning |
|---|---|
| `FRONTIER` | workable now |
| `LANDED` | a commit names it but it is still open — close it? |
| `CLAIMED` | an assignee, or a local `Status: claimed`; says whether the claim is autopilot's own and resumable, or yours and untouchable |
| `HELD` | `ready-for-human`, `needs-info`, `needs-triage` or `wontfix` — parked for a person |
| `BLOCKED` | waiting on edges, which it names |

`frontier --help` documents every flag and the exit codes it can return;
`skills/autopilot/SKILL.md` shows how a run uses them. Repos are discovered by
the setup skill's own output, `docs/agents/issue-tracker.md`.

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
