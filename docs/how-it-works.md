# How autopilot works

Autopilot is one skill file, [`skills/autopilot/SKILL.md`](../skills/autopilot/SKILL.md). It is a sequencer: each step names a skill from another pack, and the model reads and follows that skill. Autopilot adds only the rules no pack has:

- **Ask:** who answers a question when you're away.
- **The merge gate.**
- **Roles and routes:** which model does which job.
- **Ticket weight.**
- **The unattended run:** `launch` and `run`.

Two small scripts enforce what prose can't. `run-guard.sh` blocks hard stops during a run, and `acceptance` decides when a run is done.

## The pieces

```mermaid
flowchart TB
  you(["You: /autopilot &lt;command&gt;"]) --> harness["Harness<br/>Claude Code · T3 · Codex"]
  harness --> skill["autopilot SKILL.md<br/>the sequence + autopilot's own rules<br/>(T3.md adapter · flows skill)"]
  skill -->|reads and follows| pocock["Matt Pocock's skills<br/>decide · design · spec · build · review"]
  skill -->|Skill tool| gstack["gstack<br/>UX · eng review · security · QA · deploy"]
  skill -.->|optional| pstack["pstack<br/>prove · blast radius · reflect"]
  pocock & gstack & pstack --> repo["Target repo<br/>CLAUDE.md routing · charter.md · acceptance.json<br/>issue tracker · pull requests"]
  guard["bin/run-guard.sh<br/>PreToolUse hook"] -.blocks risky commands during a run.-> harness
  acc["bin/acceptance"] -->|runs acceptance.json:<br/>DONE / NOT DONE| skill
```

## Dependencies

### Skill packs

| Pack | Required? | What autopilot uses it for |
|---|---|---|
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | yes | `setup-matt-pocock-skills`, `grill-with-docs`, `grilling`, `codebase-design`, `improve-codebase-architecture`, `triage`, `to-spec`, `to-tickets`, `implement-spec`, `implement`, `tdd`, `code-review`, `diagnosing-bugs`, `prototype`, `wayfinder` |
| [gstack](https://github.com/garrytan/gstack) | yes | `/plan-design-review`, `/design-consultation`, `/design-shotgun`, `/design-review`, `/plan-eng-review`, `/cso`; also routed to by hand: `/qa-only`, `/qa`, `/land-and-deploy`, `/canary` |
| [pstack](https://github.com/cursor/plugins/tree/main/pstack) | optional | `/pstack:create-verification-skill`, `/pstack:maintain-verification-skill`, `/pstack:blast-radius`, `/pstack:interrogate`, `/pstack:reflect`, `/pstack:correct`, design red flags. Without it, autopilot skips each `/pstack:` step and names it in the report. `--prove` needs it. |
| `flows` (this repo) | yes | Maps user flows before grilling, which no pack does. |

`python3 -m pytest -q` in this repo fails, naming the skill, if a pack upgrade removes or renames one that autopilot calls.

### Tools on the machine

| Tool | Used by |
|---|---|
| `git` | everything: worktrees per ticket, branches, merges |
| `gh` (logged in) | PRs, PR reviews and the merge gate's `gh pr merge --match-head-commit` |
| `python3` (stdlib only) | `bin/acceptance` and the test suite |
| `jq` | `bin/run-guard.sh`, which parses the hook's JSON input |
| Bun ≥ 1.3.3 | gstack's `./setup` |
| Claude Code, and optionally T3 and Codex | the harnesses; see [T3.md](../skills/autopilot/T3.md) |

## Process flow

### Day to day (attended planning, unattended build)

```mermaid
flowchart TD
  setup["/autopilot setup<br/>once per repo"] --> start{What do you have?}
  start -->|raw issues| triage["/autopilot triage<br/>Pocock triage → groups → build order"]
  start -->|an idea| oh["/office-hours (you run it)"] --> plan
  start -->|a feature| plan
  start -->|messy codebase| arch["/autopilot architecture<br/>findings filed as needs-triage"] --> triage
  triage -->|related or big| plan
  triage -->|standalone ready issue| build
  plan["/autopilot plan<br/>flows → grill-with-docs → UX → codebase-design<br/>→ /plan-eng-review → to-spec → to-tickets"] --> build
  build["/autopilot build (unattended)"] --> merged[(merged PR)]
  merged -->|every few builds| harden["/autopilot harden<br/>reflect → correct"]
  merged -->|you ship| deploy["/land-and-deploy → /canary"]
```

### Inside one build

Each ticket runs in its own worktree. Tickets in the same wave run in parallel.

```mermaid
flowchart TD
  checks["Setup check<br/>Ticket-graph check<br/>(--prove: verify skill)"] --> waves["Show the order<br/>wave 1, wave 2, …"]
  waves --> ticket
  subgraph ticket["Per ticket (implement-spec)"]
    tdd["TDD worker<br/>failing tests only"] --> builder["Builder<br/>makes them pass,<br/>tests unchanged"] --> trev["Fresh ticket review"]
  end
  ticket --> pr["Integration branch + draft PR"]
  pr --> dr["/design-review<br/>(UI only)"] --> prove["Prove<br/>(only with --prove)"] --> irev["Independent PR review<br/>(fresh session)"] --> cso["/cso<br/>(Heavy or risky diff)"]
  cso --> gate{Merge gate}
  gate -->|all clean| merge["gh pr merge --squash<br/>--match-head-commit"]
  gate -->|a failure| arbiter{Arbiter}
  arbiter -->|continue| fixer["Fresh fixer<br/>(max 5 per PR)"] --> dr
  arbiter -->|park| human["Decision list<br/>waits for you"]
  arbiter -->|scrap| replan["Back to plan's Architecture"]
```

The merge gate passes only when every one of these holds on the PR's current head:
- Prove passed, if it ran;
- every ticket review and the PR review are clean;
- `/cso` is clean, if it was triggered;
- the repo's CI entry point is green locally.

### Unattended: launch and run

`/autopilot launch` is attended and short. `/autopilot run` is the long unattended part. A run is done when `bin/acceptance` says so, not when the tickets run out.

```mermaid
sequenceDiagram
  actor You
  participant L as /autopilot launch
  participant R as Run lead (Fable, high effort)
  participant G as run-guard.sh
  participant U as Units (fresh subagents)
  participant A as bin/acceptance

  You->>L: /autopilot launch
  L->>L: Preflight: setup check, charter + acceptance.json merged,<br/>baseline acceptance, guard status per harness
  L->>You: ask: fallback for a harness with no guard? (if needed)
  L->>L: Brief: run id, completion condition (/goal), turn bound
  L->>You: ask: Start this run? (recommended: start)
  alt Claude Code
    L->>You: prints the /goal line for you to type
  else T3
    L->>R: t3_thread_launch (idle, full-access) → read back → send /goal
  end
  R->>G: run-guard.sh on RUN_ID
  loop each turn until the completion condition holds or the bound
    R->>R: Reload state (charter, acceptance list, parent issue)
    R->>U: next unit: plan --auto · build · wayfinder ticket · diagnosing-bugs
    U-->>R: result + evidence
    R->>A: bin/acceptance refs/remotes/origin/BASE
    A-->>R: verdict: DONE or NOT DONE
  end
  R->>G: run-guard.sh off RUN_ID
  R->>You: status table + closing list (decisions, hard-stop commands)
```

### Who answers a question when you're away (Ask)

The charter's `## Autonomy` section puts each kind of decision in a tier:

| Tier | Who decides | Example |
|---|---|---|
| agent | the agent takes its recommended answer | naming, file layout |
| panel | a red team challenges it, then the arbiter picks | new seams, data model, ticket slicing |
| returned | the panel decides now, and you 👍 or ✗ it afterwards | pricing, paid vendors, customer copy |
| human | it waits on the decision list, and the rest of the work goes on | anything live, public contracts |

Hard stops always wait for you, whatever the charter says. During a run, `run-guard.sh` blocks the guarded ones at the shell (`run-guard.sh status` lists its categories), and the merge gate holds the judgment ones in build's **Hard stops**, such as migrations and changes to `acceptance.json`.
