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
  skill -->|Skill tool| gstack["gstack<br/>UX · eng review · QA · deploy"]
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
| [gstack](https://github.com/garrytan/gstack) | yes | `/plan-design-review`, `/design-consultation`, `/design-shotgun`, `/design-review`, `/plan-eng-review`; also routed to by hand: `/qa-only`, `/qa`, `/land-and-deploy`, `/canary` |
| [pstack](https://github.com/cursor/plugins/tree/main/pstack) | optional | `/pstack:create-verification-skill`, `/pstack:maintain-verification-skill`, `/pstack:blast-radius`, `/pstack:interrogate`, `/pstack:reflect`, `/pstack:correct`, design red flags. Without it, autopilot skips each `/pstack:` step and names it in the report. `--prove`, `verify` and `harden` need it and stop without it. |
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
  triage -->|too big| plan
  triage -->|shares files or needs an order| spec["to-spec → to-tickets<br/>one spec with edges"] --> build
  triage -->|standalone ready issue| build
  plan["/autopilot plan<br/>flows → grill-with-docs → UX → codebase-design<br/>→ /plan-eng-review → to-spec → to-tickets"] --> build
  build["/autopilot build (unattended)"] --> merged[(merged PR)]
  merged -->|every few builds| harden["/autopilot harden<br/>reflect → correct → decision review"]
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
  pr --> dr["/design-review<br/>(UI only)"] --> prove["Prove<br/>(only with --prove)"] --> irev["Independent PR review<br/>(fresh session)"] --> sec["/security-review<br/>(Heavy or risky diff)"]
  sec --> gate{Merge gate}
  gate -->|all clean| merge["gh pr merge --squash<br/>--match-head-commit"]
  gate -->|a failure| arbiter{Arbiter}
  arbiter -->|continue| fixer["Fresh fixer<br/>(max 5 per PR)"] --> dr
  arbiter -->|park| human["Decision list<br/>waits for you"]
  arbiter -->|scrap| replan["Back to plan's Architecture"]
```

The merge gate passes only when every one of these holds on the PR's current head:
- Prove passed, if it ran;
- every ticket review opens with CLEAN for its candidate, and the PR review with CLEAN for the head;
- `/security-review` is CLEAN for the head, if it was triggered;
- the repo's CI entry point is green locally.

### Unattended: launch and run

`/autopilot launch` is attended and short. `/autopilot run` is the long unattended part. A run is done when `bin/acceptance` says so, not when the tickets run out. With no charter there is no acceptance list: the run is done when every named spec is merged.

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

## Tickets

Every unit of work is a ticket in the repo's tracker: GitHub issues, or markdown files under `.scratch/<feature>/issues/`, depending on `docs/agents/issue-tracker.md`. A ticket's state is its triage label, from `docs/agents/triage-labels.md`.

### The lifecycle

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

- **`build` and `run` take only `ready-for-agent` work.** That means either a spec with its tickets (each with a `Blocked by:` line) or one standalone issue. Raw issues carry no order, so `build` asks to run triage first.
- **Two places make `ready-for-agent` tickets without triage:**
  - `plan`, whose `to-tickets` step writes them already sliced and ordered;
  - a run, when every spec is merged but an acceptance check is still red. Its `diagnosing-bugs` step files the fix as a ready ticket.
- **`needs-triage` is always yours.** Architecture findings, QA reports and your own issues wait there until you run `/autopilot triage`. This is deliberate: deciding what's worth building is the judgment the run doesn't make.

### Triage: what happens to each issue

`/autopilot triage` runs Pocock `triage`. You pick each issue and approve its outcome, then approve how the `ready-for-agent` ones are grouped:

| Triage result | Next step |
|---|---|
| ready, stands alone | `/autopilot build #<n>`, a one-ticket build |
| ready, shares files with others or needs one first | `to-spec` on the group, then `to-tickets` (writes `Blocked by:`), then `/autopilot build <spec>` |
| too big for one PR, or a new seam | `/autopilot plan`. For an architecture candidate, plan's **Decide** runs the skill's **Grilling loop** on it. |
| rejected | closed with the reason, plus an ADR if a later review would suggest it again |
| `needs-info` / `ready-for-human` | build never touches it |

Groups follow dependencies, never themes. Issues that share files or need an order are one group, so the spec's `Blocked by:` edges carry the order: `build` and `run` read order nowhere else. Separate groups are independent, which is what makes launching several of them at once safe. Before you approve, triage shows each group's waves, collisions included. It ends with the build commands; their order is a suggestion, never a dependency.

### Attended or headless

| Step | Attended (you call it) | Headless (inside `run`) |
|---|---|---|
| Find architecture candidates | `/autopilot architecture` | never |
| Triage `needs-triage` issues | `/autopilot triage` | never |
| Plan a feature into tickets | `/autopilot plan` (you answer the grilling) | `plan --auto` on a region of the charter with no spec; [Ask](#who-answers-a-question-when-youre-away-ask) decides by each decision's size and the charter's tiers |
| Build ready tickets | `/autopilot build <spec>` or `#<n>` | the run picks a spec with ready tickets |
| Fix a red acceptance check | you file an issue and triage it | `diagnosing-bugs` files a ready fix ticket |
| Merge | the merge gate, the same in both | the merge gate |
| Decisions | asked in the session | posted on the parent issue's decision list; the run goes on with other work |

**Moving a backlog to headless:** triage it yourself first, so the work is in specs with ready tickets. Then use `/autopilot launch` with those specs named, for example "launch, build specs X and Y". This needs no charter. A charter adds `plan --auto` for work that has no tickets yet, and an acceptance list that decides when the run is done. Without a charter, the run is done when every named spec is merged.

### Architecture review → autopilot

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

### Who answers a question when you're away (Ask)

Before any tier applies, a sizer sizes each unattended decision by what a wrong answer costs: Gated (money, live data, a deploy, secrets, auth, a public contract or a data model used outside the repo), Large, Medium or Small. Under `--auto-grill` outside `plan --auto` the size is recorded but does not change who answers (see Ask); the rest of this paragraph is about every other unattended run. The size selects a tier, and the charter's `## Autonomy` section pins each kind of decision to one. The stricter of the two decides. A Gated decision always waits on you, with a recommendation the panel prepared or, after a re-size, the answer as built. A Large decision is debated, and it waits only when the debate ends without consensus. With no charter nothing is pinned, so the size alone decides and the kinds listed above are the default gate list. A decision is sized again, never down, when tickets come to depend on it, and the run's final report counts decisions per size and the re-sizes.

The charter's `## Autonomy` section puts each kind of decision in a tier:

| Tier | Who decides | Example |
|---|---|---|
| agent | the agent takes its recommended answer | naming, file layout |
| panel | a red team challenges it, then the arbiter picks; a Medium decision whose arbiter upholds an objection is built as `returned` | new seams, data model, ticket slicing |
| returned | the panel decides now, and you 👍 or ✗ it afterwards | pricing, paid vendors, customer copy |
| debate | two fresh cynics challenge it and the arbiter rules, for up to three rounds; with no consensus it reaches you | a data shape or a seam other regions build on |
| human | it waits on the decision list, and the rest of the work goes on | anything live, secrets, auth, public contracts and data models used outside the repo |

Hard stops always wait for you, whatever the charter says. During a run, `run-guard.sh` blocks the guarded ones at the shell (`run-guard.sh status` lists its categories), and the merge gate holds the judgment ones in build's **Hard stops**, such as migrations and changes to `acceptance.json`.
