# /autopilot

`/autopilot` is a thin sequencer over three Claude Code skill packs:

- [gstack](https://github.com/garrytan/gstack) for product, UX and deploys;
- [Matt Pocock's skills](https://github.com/mattpocock/skills) for decisions, architecture, specs, test-first builds and code review;
- [pstack](https://github.com/cursor/plugins/tree/main/pstack) for proving changes in the running app and hardening against repeat mistakes.

Every step calls a skill from one of those packs. The [autopilot skill](skills/autopilot/SKILL.md) lists the rules it adds.

## Quick start

```text
/autopilot setup     # once per repo; installs any missing pack on first use (asks first)
/autopilot triage    # sort raw issues into ready work, with a build order
/autopilot plan      # design a feature and turn it into tickets
/autopilot build     # unattended: build, review, merge (add --prove for runtime proof)
/autopilot launch    # unattended: charter, acceptance checks, then a started run
/autopilot harden    # reflect on repeat mistakes and propose checks
/autopilot help      # which command or skill fits your situation
```

Not sure where to start? `/autopilot help "<what you're trying to do>"`.

## How it works

Autopilot is one skill file that calls skills from the packs in order. It adds only the rules no pack has: who answers a question when you're away (Ask), the merge gate, which model runs which role, ticket weight, and the unattended run. Two small scripts enforce what prose can't: [`run-guard.sh`](skills/autopilot/bin/run-guard.sh) blocks hard stops during a run, and [`acceptance`](skills/autopilot/bin/acceptance) decides when a run is done.

```mermaid
flowchart LR
  you(["/autopilot &lt;command&gt;"]) --> skill["autopilot<br/>SKILL.md"]
  skill -->|decide · design · spec · build · review| pocock["Matt Pocock's skills"]
  skill -->|UX · eng review · QA| gstack["gstack"]
  skill -.->|prove · blast radius · reflect<br/>optional| pstack["pstack"]
  skill --> repo["your repo<br/>charter · tickets · PRs"]
  guard["run-guard.sh"] -.blocks risky commands during a run.-> repo
  acc["acceptance"] -->|DONE / NOT DONE| skill
```

```mermaid
flowchart LR
  subgraph sources["Where issues come from"]
    arch["architecture<br/>(improve-codebase-architecture)"]
    qa["/qa-only bug reports"]
    you["issues you file"]
  end
  sources -->|needs-triage| triage["triage<br/>(attended)"]
  setup["setup<br/>once"] --> triage
  triage -->|ready-for-agent, alone| build
  triage -->|shares files or needs an order| spec["to-spec, to-tickets<br/>(one spec, edges)"] --> build
  triage -->|too big| plan["plan<br/>(attended)"]
  plan -->|spec + tickets| build["build<br/>(unattended)"] --> gate{"merge<br/>gate"} --> merged[(merged PR)]
  charter["charter"] --> launch["launch"] --> run["run<br/>(unattended loop)"]
  run -->|plan --auto| plan
  run -->|build| build
  run -->|bin/acceptance| done(["DONE"])
  merged --> harden["harden"]
```

The run never takes `needs-triage` issues. Triage is always yours; see [Tickets](docs/how-it-works.md#tickets).

### The flows in detail

**Inside one build.** Each ticket gets its own worktree, a TDD worker and builder pair, and an independent review. The PR then passes the merge gate. ([details](docs/how-it-works.md#inside-one-build))

```mermaid
flowchart TD
  checks["Setup check<br/>Ticket-graph check<br/>(--prove: verify skill)"] --> waves["Show the order<br/>wave 1, wave 2, …"]
  waves --> ticket
  subgraph ticket["Per ticket (implement-spec)"]
    tdd["TDD worker<br/>failing tests only"] --> builder["Builder<br/>makes them pass,<br/>tests unchanged"] --> trev["Fresh ticket review"]
  end
  ticket --> pr["Integration branch + draft PR"]
  pr --> dr["/design-review<br/>(UI only)"] --> prove["Prove<br/>(only with --prove)"] --> irev["Independent PR review<br/>(fresh session)"] --> sec["/security-review<br/>(Heavy or risky diff)"]
  sec --> gate{Merge gate}
  gate -->|all clean| merge["gh pr merge --squash<br/>--match-head-commit"]
  gate -->|a failure| arbiter{Arbiter}
  arbiter -->|continue| fixer["Fresh fixer<br/>(max 5 per PR)"] --> dr
  arbiter -->|park| human["Decision list<br/>waits for you"]
  arbiter -->|scrap| replan["Back to plan's Architecture"]
```

**Unattended: launch and run.** Launch is short and attended. The run is the long unattended loop, and it ends when `bin/acceptance` says DONE (with no charter, when every named spec is merged), not when the tickets run out. ([details](docs/how-it-works.md#unattended-launch-and-run))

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
  R->>You: status table + decision counts + closing list (decisions, hard-stop commands)
```

**The ticket lifecycle.** Issues you or a review file wait at `needs-triage` until you triage them; tickets from `plan` and the run's fix tickets start at `ready-for-agent`, the only state `build` and `run` take. ([details](docs/how-it-works.md#the-lifecycle))

```mermaid
stateDiagram-v2
  direction LR
  [*] --> needs_triage: architecture finding,<br/>/qa-only report, issue you file
  [*] --> ready_for_agent: plan / plan --auto<br/>(to-spec → to-tickets),<br/>run's fix ticket for a red check
  needs_triage --> ready_for_agent: triage (you)
  needs_triage --> needs_info: triage (you)
  needs_triage --> ready_for_human: triage (you)
  needs_triage --> wontfix: triage (you)
  needs_info --> needs_triage: answer arrives
  ready_for_agent --> in_PR: build / run<br/>(TDD worker → builder → review)
  in_PR --> closed: merge gate passes
  in_PR --> parked: arbiter parks it<br/>(decision list)
  parked --> in_PR: you 👍 a fix
  ready_for_human --> closed: you build it
  wontfix --> [*]
  closed --> [*]
```

**Architecture review → autopilot.** `/autopilot architecture` files its findings for triage. Triage sends each one to a build, a spec or a plan, or rejects it. ([details](docs/how-it-works.md#architecture-review--autopilot))

```mermaid
flowchart TD
  a["/autopilot architecture [direction]<br/>improve-codebase-architecture: Explore + HTML report<br/>+ autopilot files the findings"] --> p["Parent issue<br/>'Architecture review YYYY-MM-DD'"]
  p --> c["One sub-issue per candidate<br/>needs-triage · enhancement · Blocked by:"]
  c --> t["/autopilot triage (you)"]
  t -->|reject| x["closed + ADR"]
  t -->|small, alone| b1["/autopilot build #n"]
  t -->|shares files or needs an order| s["to-spec → to-tickets"] --> b2["/autopilot build spec<br/>or launch with the spec named"]
  t -->|new seam| pl["/autopilot plan<br/>Decide = the skill's Grilling loop"] --> b2
```

The tables behind these diagrams (each pack's role, the triage outcomes, attended versus headless, and who answers questions) are in **[docs/how-it-works.md](docs/how-it-works.md)**. Every command, option, file and tool is listed in **[docs/reference.md](docs/reference.md)**.

Outside the flow: `/qa-only` and `/qa` test the running app by hand, and `/pstack:arena` weighs competing designs.

## Commands

| Command | Attended? | What it does |
|---|---|---|
| `help [question]` | yes | Names the command or pack skill that fits, like Pocock's `ask-matt`. |
| `setup [repo]` | yes, once per repo | Installs missing required packs once per machine, after one approval. It offers pstack as optional and configures its model roles when installed. Then it runs `setup-matt-pocock-skills`, writes autopilot's `## Skill routing` block, and opens a draft PR. When setup is given `--prove`, it runs `/autopilot verify` (needs pstack) on the setup branch before opening the PR. |
| `architecture [direction]` | yes | Pocock `improve-codebase-architecture` explores the code and writes its HTML report. Then the findings are filed: one parent issue plus one `needs-triage` sub-issue per candidate, with `Blocked by:` order and diagrams, for `triage` to pick up later. |
| `triage [repo]` | yes | Pocock `triage` labels each issue. The `ready-for-agent` ones get grouped by dependency, never by theme: a standalone issue builds alone, issues that share files or need an order go through `to-spec` and `to-tickets` so the spec's edges carry the order, and big ones go to `plan`. Separate groups are independent, and you see each group's waves before you approve. `build` never takes raw issues. |
| `plan [repo]` | yes (or `--auto-grill`) | `grill-with-docs` → UX (`/plan-design-review`, `/design-consultation`, `/design-shotgun` or `prototype`) → `codebase-design` + pstack red flags → `/plan-eng-review` → `to-spec` → `to-tickets`. |
| `build [repo]` | no | Setup check → call `/autopilot verify` first when build is given `--prove` (needs pstack) → ticket-graph check → `implement-spec` → `/design-review` (UI) → Prove (**off by default**; `--prove` adds `verify-<app>` + `blast-radius`) → independent `claude -p` review → `/security-review` when Heavy or risky (anything but CLEAN parks the PR) → arbiter → merge gate → report. |
| `verify [repo]` | yes | Creates the repo's verify skill if it is missing and refreshes it if stale. When called directly, it refreshes existing skills regardless of age. `build` calls it with `--prove`. Needs pstack. |
| `harden` | yes | Runs `reflect` and `correct` to propose types, lint rules, or tests for repeat mistakes, then the decision review. Needs pstack. |
| `routes [show \| set \| reset]` | yes | Shows or changes which harness and model runs each role, for this run, this repo or this machine. |
| `charter` | yes | Writes `docs/agents/charter.md` and `docs/agents/acceptance.json` from your goals, dry-runs the checks and creates the parent issue: the standard an unattended run decides against. |
| `launch [repo]` | yes, short | Preflight → Brief → Confirm → Start → Owner's thread. Starts an unattended `run`: prints the `/goal` line on Claude Code, and opens the run thread itself under T3. |
| `run` | no | The loop `launch` starts. It plans and builds from the charter until `bin/acceptance` says DONE (with no charter, until every named spec is merged) or the turn bound, with at most one extension it grants itself, is reached. |

Options for the commands above

- `--auto-grill` (plan) has the agent draft each decision's recommended answer for arbiter signoff. A new architecture seam still goes to the owner. See **Decide** in [`/autopilot plan`](skills/autopilot/SKILL.md#autopilot-plan).
- `--auto` (plan): run planning unattended against the charter. Requires `docs/agents/charter.md`.
- `--prove`: turn on Prove (the verify-skill check, `verify-<app>` and `blast-radius`). It is off by default because it costs a lot of tokens, and it needs pstack.
- `--builder <model>` sets a run override of the builder route (see `/autopilot routes`).
- `--judge <model>` sets a run override of the judge routes (see `/autopilot routes`).

`/office-hours`, `/autoplan` and `/pstack:arena` stay human-only. Autopilot never calls them. Use `arena` occasionally, when one attempt at a design would lock in the wrong shape: it fans out N candidates, picks a base and grafts in the best parts of the rest, so it costs several runs.

## How it avoids pack collisions

Each pack writes config into a repo. gstack offers its own `## Skill routing` block in CLAUDE.md, which routes to `/review`, `/investigate`, `/spec` and `/autoplan`. That gives some jobs a second owner. `setup` writes autopilot's own `## Skill routing` block instead, with one owner per job. Once that heading exists, gstack never offers its block, and no global setting changes.

## Proof (the verify skill)

Prove uses a repo-specific pstack verification skill, `.claude/skills/verify-<app>/`, and its feature map to drive the real app and capture evidence.

Prove is **off by default**, because it costs a lot of tokens. Add `--prove` to a build to turn it on.

- **Owned by `/autopilot verify`.** Setup and build call it with `--prove`. It creates a missing skill with `/pstack:create-verification-skill` and uses `/pstack:maintain-verification-skill` to refresh it when the last commit touching its directory is 3+ days or 10+ commits stale, or when the skill has never been committed. The commit count is relative to the base HEAD.
- **Runs** in build's **Prove** with `--prove`, alongside `blast-radius`. It runs against local dev only.

## Installing

Clone this repo and link the skill so it loads in every project:

```bash
git clone https://github.com/orloworks/pocock-orchestration.git ~/Projects/pocock-orchestration
ln -s ~/Projects/pocock-orchestration/skills/autopilot ~/.claude/skills/autopilot
ln -s ~/Projects/pocock-orchestration/skills/flows ~/.claude/skills/flows
```

For Codex, link both skill directories under `~/.agents/skills/` using the same commands with that destination. Open a fresh T3 Codex session in the target repository and invoke `$autopilot setup`. Use `$autopilot routes` to see or change effective routes. See the [T3 execution guide](skills/autopilot/T3.md).

For Claude, run `/autopilot setup` in any repo. Setup lists any missing required packs (gstack and Pocock), asks once, and installs them with your approval. It also offers pstack as optional.

| Pack | Installed with |
|---|---|
| gstack | `git clone … ~/.claude/skills/gstack && ./setup` (needs Bun ≥ 1.3.3; registers hooks) |
| Pocock | `npx skills@latest add mattpocock/skills -g` plus `implement-spec` |
| pstack (optional) | `claude plugin install pstack@cursor-plugins`, then `setup-pstack` for model roles |

Updates to the packs are manual. gstack's `update_check` and `auto_upgrade` are kept off, so a skill can't change in the middle of a run.

## Upgrading the packs

Upgrade by hand: run `/gstack-upgrade`, `npx skills@latest update -g`, or `claude plugin update pstack@cursor-plugins`. Then run this repo's check:

```bash
cd ~/Projects/pocock-orchestration && python3 -m pytest -q
```

The check fails and names the skill if an upgrade removed or renamed one that autopilot calls. Set `AUTOPILOT_REQUIRE_PSTACK=1` to make the pstack checks fail instead of skip when pstack isn't installed.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `build` asks to run setup | Say yes. It runs setup, then continues the build. |
| Prove failed with "cannot run" (only with `--prove`) | The dev environment or a secret is missing. The run says which one. |
| Two skills compete for one job | Re-run `/autopilot setup` to regenerate the routing block. |
| A pack skill is "missing" | Run `/autopilot setup`, where setup's **Packs** reinstalls it after one approval. |
| pstack reviewers all run on one model | Run `setup-pstack` to configure its review roles. |

## Layout

```text
skills/autopilot/SKILL.md      the skill: the sequence and autopilot's own rules
skills/autopilot/T3.md         T3 adapter: dispatch, checkouts, the route editor
skills/autopilot/bin/          run-guard.sh (run guard hook) and acceptance (done verdict)
skills/flows/SKILL.md          maps user flows before planning
docs/how-it-works.md           diagrams: packs, build, launch and run, Ask
docs/reference.md              commands, options, routes, files and tools
docs/adr/                      decisions about autopilot itself
tests/                         checks every routed skill is installed and key rules hold
```
