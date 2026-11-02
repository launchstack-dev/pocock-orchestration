---
name: autopilot
description: Drives the engineering pipeline unattended across every repo — runs the AFK-able tickets to green, batches the decisions, queues the irreversible ones.
argument-hint: "repo or map to drive, --arch [repo] to review its architecture into tickets, or nothing to survey everything; --cycles N caps each ticket's repair cycles"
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
  a **Decide** — close it? — never a Drive. LANDED is a status of an open
  ticket; work closed this run is reported as **Closed**.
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

A skill resolves **per name**, at the first of `~/.claude/skills/<name>` and
`~/.agents/skills/<name>` that holds a `SKILL.md`: the Pocock skills are in
both (symlinked), gstack's only in the first. Every later step and every brief
passes resolved paths, never a guessed directory:

```bash
FRONTIER=~/.claude/skills/autopilot/bin/frontier
skill() { for d in ~/.claude/skills ~/.agents/skills; do [ -f "$d/$1/SKILL.md" ] && echo "$d/$1" && return; done; return 1; }
skill code-review && skill triage && "$FRONTIER" --help >/dev/null && echo "tools ok"
```

### The routing table

Each job a run does has one owning skill, so gstack and Pocock skills never
compete for it. This table is the only list of them: the modes and the README
name the **job**, and come here for the skill.

**Use** is derived, never chosen: a skill whose frontmatter carries
`disable-model-invocation: true` cannot be invoked, so a subagent **reads**
`SKILL.md` and follows it, minus the cut steps; any other is **invoked**
through the Skill tool at full fidelity. **Fingerprint** is the first 12 hex of
the sha256 of the `SKILL.md` the behaviour facts were checked against. Neither
pack is pinned — gstack updates itself, `npx skills` re-installs — so
`tests/test_routing_table.py` resolves each owner as above and fails, naming
the skill, when it is missing, its **Use** no longer matches its frontmatter,
or its fingerprint changed. Then re-read that skill, re-check its row, and
update the fingerprint. A fingerprint of `—` marks a repo-local owner, resolved
per repo at run time and not checked.

| Job | Owner | Pack | Use | Cut steps | Spawns agents | Asks the user | Edits code | Driver's adaptation | Fingerprint |
|---|---|---|---|---|---|---|---|---|---|
| implement | `implement` | pocock | read | the last two: "use /code-review", "Commit your work" | none itself | no | yes | the driver commits, then dispatches review — run as written the review is three-dot over uncommitted work and passes vacuously | `6d3fd9e83b8f` |
| implement (test-first loop) | `tdd` | pocock | invoke | none | none | yes — confirms the seams before any test | yes | the brief carries the spec's pre-agreed seams, so it never asks; a spec naming none is **decide** | `5e6b9c16b547` |
| review | `code-review` | pocock | invoke | none | 2, parallel (Standards, Spec); their prompts do not forbid delegation | yes — for a missing fixed point or spec | no | the brief passes the pre-ticket commit and the spec path, so it never asks | `9cf46653dd9c` |
| prove | `verify-<app>` | repo | per repo | per repo | per repo | per repo | must not | skipped if absent: verdict `skipped: no verification skill`; gstack `verify` never stands in | — |
| security | `cso` | gstack | invoke | none | up to 3 investigation workers and up to 3 independent challengers | no — surfaces findings, does not wait | no — proposes repair candidates, never changes the branch | the security brief denies it agents, so it runs its own "sequential challenge; independent agent unavailable" pass | `ebf891082d33` |
| research | `research` | pocock | invoke | none | 1 background agent, which holds the Agent tool and re-fires | no | no — writes one cited Markdown file | the dispatched agent does the reading itself (budget line); serial, one at a time | `af378829f015` |
| prototype | `prototype` | pocock | invoke | the fold into real code | none | yes — which branch (logic or UI), if the user is around | yes — throwaway, on its own branch | the brief names the branch, so it never asks; nothing folds into main — the verdict is the user's (**decide**) | `2579ecf89a7f` |
| debug | `diagnosing-bugs` | pocock | invoke | the closing hand-off to architecture review | none | yes — when no feedback loop can be built; shows hypotheses but proceeds if AFK | yes — fix and regression test | no loop is **park** with what was tried; an architecture hand-off goes to **Findings** | `b9339b09ee39` |
| hand-over | `triage` | pocock | read | all but the disclaimer and the `ready-for-human` brief structure (`AGENT-BRIEF.md`) | none | yes — waits for direction | no — writes tracker labels and comments | read for the park comment's shape and the disclaimer, never run | `91e2817ecb68` |
| architecture review | `improve-codebase-architecture` | pocock | read | step 2's closing question and step 3 (the grilling loop) | 1, to walk the codebase | yes — "Which of these would you like to explore?" | no; step 3 edits `CONTEXT.md` | steps 1–2 only, the reviewer walks the codebase itself; see [ARCH-MODE.md](ARCH-MODE.md) | `7b76f01b0eef` |
| spec | `to-spec` | pocock | read | step 2's "Check with the user that these seams match their expectations" | none | yes — confirms the seams | no — publishes one spec, labelled `ready-for-agent` | the gate's approval stands in for the seam check | `5d26479544b0` |
| tickets | `to-tickets` | pocock | read | step 4, the quiz, through "Iterate until the user approves the breakdown" | none | yes — quizzes the breakdown until approved | no — publishes one ticket per slice, with blocking edges | the breakdown is written and listed under arch mode's **Approved** bucket; the `--arch` run that made the tickets drives none of them, so the user sees the breakdown before any later run can drive it | `5ecdf1d4df8a` |
| checklist | `wizard` | pocock | invoke | running it | none | yes — confirms the stages | writes one script, never runs it | the stage list goes into the **decide** item instead of a live confirm | `7fb2b4ba2387` |

Plan review is a job with no owner yet; it is reserved for the `plan-mode`
spec. Never routed inside a run: gstack `review`, `investigate`, `spec` and
`verify` (`verify` edits code).

## Step 1 — Survey

**With `--arch`, the survey is the architecture review, not `$FRONTIER --scan`.**
Follow [ARCH-MODE.md](ARCH-MODE.md), scoped to the named repo, or this one if
none is named. Steps 2 and 3 do not run: arch mode routes, claims and drives
nothing — it gates candidates into tickets, reports, and stops. Everything
ARCH-MODE.md points back to in this file still binds.

Otherwise, run `$FRONTIER --scan` (add `--roots` if the user's repos live
elsewhere). With an argument naming a repo or map, scope to that instead.

**`--cycles` takes an integer ≥ 1.** Anything other than an integer ≥ 1 after
`--cycles` stops the run before the first claim and reports the flag.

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
to you in the first place. Step 3's **Frontier** gate re-checks immediately
before each claim, so a claim taken since the survey is caught.

## Step 2 — Route the frontier

Every workable ticket gets exactly one route, by type and by risk. Read the
route table for the scope you are in:

- A `ready-for-agent` queue — build work from `to-tickets`: [QUEUE-MODE.md](QUEUE-MODE.md)
- A `wayfinder:*` map — decision work: [MAP-MODE.md](MAP-MODE.md)

Arch mode is **not a third row** here: this table routes tickets that exist,
and [ARCH-MODE.md](ARCH-MODE.md) starts with none — it produces them. Its output
*enters* this table as a `ready-for-agent` queue once the **tickets** job has run, and
only on a later run's survey: the `--arch` run that made the tickets drives none
of them. The review it dispatches is the **architecture review** job's row in
Step 0's routing table, which is a different table.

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

This is the only copy of the list. The modes and the README point here, because
a shorter copy elsewhere gets read as the whole rule.

## Writing a dispatch brief

Every brief carries **the brief core**, and each brief below lists only what it
adds:

- **Evidence supremacy**, the block below, verbatim.
- **The budget line** from **Delegation**, verbatim, last.
- **The evidence demand**: return the commands run and their real output.
- Each skill it names, as its Step 0 path.

Every brief passes the rubric before it is sent.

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

**The mode's brief** — [QUEUE-MODE.md](QUEUE-MODE.md)'s implementer,
[MAP-MODE.md](MAP-MODE.md)'s gather agent, [ARCH-MODE.md](ARCH-MODE.md)'s
reviewer — adds what that mode lists.

**The reviewer brief** adds:

- "You did not write this code."
- `code-review`, named as the skill the budget line allows.
- "Invoke `code-review` with fixed point `<pre-ticket commit>`; the spec is
  `<ticket path>` with parent `<spec path>`; do not ask the user anything."
  Without the spec path `code-review` asks the user, and an unattended run
  stalls.
- Checks beyond its two axes: paths that fail open; every route, link and
  reference resolves; the arithmetic adds up; state survives a resumed run;
  and scrap-rule evidence — type casts needed to compile, or two departures of
  the same kind from the design.
- Append the budget line to each `code-review` axis prompt: those prompts do
  not forbid delegation. Each axis prompt also carries: "edit nothing and run
  no git command that moves HEAD in the repo; experiments go in scratch copies
  only." An axis agent once ran `git checkout` in the real repo.
- It edits nothing; experiments run in scratch copies only.
- On a cycle, every hard finding an earlier miss listed and no review has yet
  confirmed fixed, with: "confirm each is fixed; an unfixed one is a hard finding and counts as recurring."
- The report: review-clean yes or no, then each finding as hard or smell, with
  file:line, the failure scenario and a one-line fix, scrap evidence listed
  apart, and `code-review`'s verdict lines pasted as evidence.

**The security brief** adds:

- "You did not write this code."
- `cso`, named as the skill the budget line allows, invoked with
  `--diff --base <pre-ticket commit>`.
- "Use no Agent tool, directly or through `cso`: run its investigation
  yourself and its **sequential challenge; independent agent unavailable**
  pass in place of challengers."
- It edits nothing; repair candidates are reported, never applied.
- The report: `cso`'s opening status line and each supported finding with
  file:line, pasted.

**The prove brief** adds the **prove** job's skill as the one the budget line
allows, used without the Agent tool, editing nothing; a step that needs an
agent is reported back, and **Prove** routes it to **decide** as a tooling
problem.

**The repair brief** adds:

- "Fix exactly these", then the numbered misses: the review findings, or the
  missed gate's evidence.
- The files it may edit.
- Each new check shown failing once, in a scratch copy of the unrepaired work.
- Run the suite and lint, then, if the ticket has a commit,
  `git add <the files it may edit> && git commit --amend --no-edit` — an
  amend, never a new commit.
- The report: per fix, file:line and the failure lines; the suite tail; the
  new commit hash.

## Delegation

Some routed skills spawn agents, and some of those agents re-fire; the routing
table's **Spawns agents** column says which. Unchecked, one task measured
~450k tokens across three overlapping runs and one review reached fifty-plus
agents. Upstream's own guidance is "if you run this unattended, watch the agent
count" — so no agent autopilot dispatches spawns another unless its brief names
the skill that does.

**Every dispatch brief ends with this line, verbatim:**

> Perform this work directly. Do not spawn additional agents, and do not invoke
> any skill that dispatches its own sub-agents unless this brief names it; if a
> step seems to need that, report back instead.

**One agent in flight per ticket**: the implementer, then the reviewer, one
ticket at a time. How many repairs a ticket gets is the cycle rule in **The
gates**.

Research tickets are the one type `wayfinder` lets run outside one-per-session,
and they are also the type that re-fires — so drive them **serially**, one
agent at a time.

## Step 3 — Drive

Work one ticket at a time, recomputing the frontier after each so newly
unblocked tickets appear. Per ticket:

1. **Claim, with your name on it**, once the **Frontier** gate passes:

   ```bash
   gh issue edit <n> --add-assignee @me --add-label autopilot
   ```

   Locally, write `Status: claimed (autopilot)`.

   The **`autopilot` label is the load-bearing half**. You assign the same
   account the user does, so an assignee alone cannot say who holds a ticket —
   and a claim nobody can attribute is a claim nobody can safely release. The
   label is what lets a later run tell its own abandoned claim from work the
   user is holding.

   Every outcome that ends the ticket removes it, and every release removes
   the assignee with it (see **Outcomes**).
2. **Dispatch a fresh subagent.** The fresh window *is* the `/clear` between
   tickets that the pipeline expects, and each ticket is sized to fit one. It
   gets the mode's brief (**Writing a dispatch brief**), builds and stops,
   leaving the work uncommitted; the driver owns the commit and the review.
3. **Run the gates.** Every gate that ran passed, and a skipped **Prove** is
   reported as skipped: **advance**. A miss routes as its gate says.

Each dispatch starts clean, working from the ticket alone.

### The gates

Run in order; each states who runs it, what counts as evidence, what a miss is,
and the **Outcomes** row a miss routes to.

**The cycle rule** sits over every miss that routes to **repair**. A cycle is
one fresh agent on the repair brief; then **Suite**, the mode's gate and
**Prove**, as far as the ticket runs them, re-run on the repaired work; then,
for a ticket that runs **Review**, a **fresh Review** — a new agent on the
reviewer brief, never an earlier one, carrying every hard finding an earlier
miss listed and no review has yet confirmed fixed, to confirm each fixed.
A miss before **Review** is a cycle too.
Each miss has a count: a review's hard findings, or a pre-review miss's failing
checks. Counts compare only within one gate: a ticket that now passes a gate it
missed has made progress there, and the next gate's count is still compared
with its own last miss, if that gate has one. A finding recurs when an earlier
miss listed it: an unfixed one, or a failing check that was fixed and fails
again counts as recurring. Two findings are the same when they share a failure
scenario; the file is supporting detail, not part of the match. The ticket
keeps cycling
only while each gate's count is strictly fewer than its last miss and no hard
finding from an earlier miss comes back; a count that stalls or rises, or a
finding that recurs, is no new information → **park**,
the findings history as its evidence. The cap is **5 cycles** per ticket, or N
under `/autopilot --cycles N` (N ≥ 1) for that run; a miss once the cap is
spent → **park**. The verdict record carries the cycle number and each miss's
hard-finding list, so a resumed run continues the count instead of restarting it.

1. **Frontier.** *Runner:* driver, immediately before the claim — and for a
   **go-ahead, after yes**, in whatever session the yes arrives. *Evidence:*
   the scope's `"$FRONTIER" --json`, re-run now, lists the ticket as
   `FRONTIER` — or, for an earlier run's claim being resumed, `CLAIMED …
   resumable` (see **Resuming**) with every ticket in its `Blocked by` closed —
   `bin/frontier` ranks `CLAIMED` above `BLOCKED`, so a resumable claim never
   shows as blocked. An assignee check alone is not this gate: a
   yes given in a later session can find the ticket blocked or landed since.
   *Miss:* `CLAIMED`, a held label, `BLOCKED`, a resumable claim with an open
   blocker, or a `"$FRONTIER"` that cannot run → **skip**; `LANDED` →
   **decide**, the close question. Neither counts as a cycle.
2. **Suite.** *Runner:* driver, never the subagent. *Evidence:* typecheck and
   the full suite, re-run in the repo, with the output seen. A subagent's
   claim of success is a claim; the run is the fact. *Miss:* any red, or a
   command that could not run → **repair**.
3. **The mode's gate.** Queue mode contributes **acceptance boxes**
   ([QUEUE-MODE.md](QUEUE-MODE.md)); map mode contributes **gather evidence**
   ([MAP-MODE.md](MAP-MODE.md)), which also says which of these gates a
   gather ticket runs.
4. **Prove.** Runs only when the repo has the **prove** job's skill (the
   routing table); a skill that edits code counts as none. Without one the
   verdict is `skipped: no verification skill`, recorded and reported as that,
   never as a pass. *Runner:* driver — or, if the skill spawns agents, one fresh
   agent on the prove brief. *Evidence:* the skill's
   report from the running app. *Miss:* a skill that needs agents the prove
   brief does not allow → **decide**, a tooling problem no repair of the
   ticket's code can fix; any other failure, a failed check included, →
   **repair**.

   Then, for a ticket that runs **Review**, **commit** the work as one commit
   naming the ticket, so `landed` detection can see it later.
5. **Review.** *Runner:* a second fresh subagent on the reviewer brief —
   never the one that wrote the code. Committing first is what gives it a
   real diff: `code-review` is three-dot and ignores uncommitted work, so a
   pre-commit review passes vacuously. *Evidence:* the report.
   **Review-clean** means no hard Standards violation, no missing Spec
   requirement and no hard finding from the reviewer brief's extra checks;
   judgement-call smells go to **Findings** and do not block. *Miss:*
   anything short of review-clean → **repair**. **The scrap rule** overrides
   that: reported scrap evidence routes to **decide**, the departures as its
   evidence, even after a repair, because the question is the design and a park
   would hand it back as an implementation chore.
6. **Security.** Runs only on a ticket whose claim comment (local:
   `## Comments`) quotes a yes — the **go-ahead, after yes** row's write — and
   there it is mandatory, in this run or a resumed one. *Runner:* a fresh agent on the security brief,
   after **Review**, against the committed diff. *Evidence:* the report, opening
   **complete** with no supported findings. *Miss:* a supported finding, or a
   report that is partial or not assessed → **decide**, the findings as
   evidence; never repair, since the yes approved the intent and a security fix
   needs the user too.

**Record each verdict on the ticket** as its gate returns it — the gate, pass
or miss, the commit it ran against, the evidence or a pointer to it,
`cycle: k/N`, and an append-only list of misses: each miss's gate, count and
hard-finding list. That history is never stale and is never dropped by a
whole-body PATCH: rewrite the body with the full history each time. A
**Frontier** miss comes before this run's claim, so it writes nothing to the
ticket; it goes in the report only. On GitHub, post one verdict
comment right after the claim, first line `autopilot verdicts`, keep its id,
and edit it by id as each gate returns (`gh api -X PATCH
repos/{owner}/{repo}/issues/comments/<id> -f body=...`); a resumed run finds
it by that first line. Locally, record under `## Comments`. A resumed run
skips a gate that passed against the ticket's own commit, still at its head; a
verdict against any other commit is stale, and a gate that ran on uncommitted
work always runs again.

## Outcomes

Every ticket a run touches ends in exactly one row, and every rule, breaker and
miss elsewhere names one. State lives in the tracker (see **Resuming**), so the
two write columns are all a later run will know of what this one did.

| Outcome | GitHub write | Local write | Report bucket | Ends |
|---|---|---|---|---|
| **advance** | `gh issue close <n>` with the evidence as its comment; remove `autopilot` | `Status: resolved`; the evidence under `## Comments` | **Closed** | the ticket |
| **repair** | none — the claim stays | none | — | nothing; the ticket ends in another row |
| **park** | add `ready-for-human`; the park comment; release the claim | `Status: ready-for-human`; the park comment under `## Comments` | **Parked** | the ticket |
| **decide** | before the ticket's commit: none; a claim it holds is released. After it: the held-branch hold below | before the ticket's commit: none; a claim it holds is released (restore the pre-claim `Status:`). After it: the held-branch hold below, with `Status: ready-for-human` | **Decide** | the ticket, for this run |
| **go-ahead** | none | none | **Go-ahead** | the ticket, for this run |
| **go-ahead, after yes** | the Step 3 claim, its comment quoting the yes | the Step 3 claim, the yes quoted under `## Comments` | whichever row Drive ends it in | nothing; it enters Drive |
| **halt** | none; a ticket in flight keeps its claim (see **Resuming**) | none | the report opens with the breaker that tripped | the run |
| **skip** | before this run's claim, none; after it, remove `autopilot`, and remove `@me` only if another login is now assigned | none — the other holder's rewrite of the `Status:` line already replaced the marker | **Skipped** | the ticket, for this run |

- **Every row that ends the ticket drops autopilot's marker** — the `autopilot`
  label, or the `(autopilot)` on the `Status:` line, which a rewrite of that
  line removes. A marker left on a closed or handed-back ticket is a claim
  nobody holds.
- **Releasing the claim undoes both halves of it**:
  `gh issue edit <n> --remove-assignee @me --remove-label autopilot`. An
  assignee left without the label reads as the user's claim, which no run may
  take, so the ticket would never be routed again. Advance keeps the assignee:
  a closed ticket is never a candidate, and the name records who closed it.
- **Skip removes only what is provably this run's.** The label is always
  autopilot's. `@me` is this run's only when another login has appeared beside
  it — the claim went onto an unassigned ticket, so `@me` was ours. If no new login
  appeared (a held label took it, or the other session is the same account),
  leave the assignee: it may now be the user's hold, and leaving it errs toward
  never taking someone else's work. An earlier run's resumable claim with an
  open blocker is not this run's: `bin/frontier` cannot tell a live claim from
  an abandoned one, and the idle check sees only this checkout. Skip leaves it
  and reports it under **Skipped** as a stale claim for the user —
  **Resuming**'s "unsure whether it is idle? Report it".
- **The local close is `Status: resolved`**, the frontier's done state.
  Arch-mode #1 landed on 2026-09-19 and sat `Status: claimed` until 2026-11-02,
  blocking #2 and #3, because nothing named that write.
- **Decide writes no hold** — before the ticket's commit. It is a question,
  batched in the report; the ticket stays open and unheld, so the next run
  routes it again until answered. Park is the opposite: `ready-for-human` holds
  the ticket, and the frontier stops offering it.
- **The one exception is the held-branch hold**, for a decide after the
  ticket's commit (the scrap rule, **Security**).
  `bin/frontier` reads `landed` from HEAD's log and ranks LANDED above held,
  so an unheld ticket with its commit on the branch would read as landed, and
  a restored `Status:` would re-drive it on top of its own commit. So the
  driver preserves the commit, `git branch autopilot/held/<n> HEAD`; takes it
  off the working branch, `git reset --keep <pre-ticket commit>`; writes a
  hold — `ready-for-human` on GitHub, `Status: ready-for-human` locally — whose
  comment carries the decide question and names `autopilot/held/<n>`; releases
  the claim; and reports the ticket under **Decide**.
- **The park comment** uses the **same structure as** an agent brief
  (`AGENT-BRIEF.md` in the `triage` path resolved in Step 0), carries the
  evidence — for a ticket the cycle rule parked, its findings history — and
  notes why this one can't be delegated — judgment calls,
  external access, design decisions, manual testing.
- **Go-ahead, after yes** needs an explicit yes for that item — never a batch
  answer, never inferred from silence. It is still never autonomous: the yes
  moves the ticket into Step 3 at its **Frontier** gate, under the same cycle
  rule and breakers.

**The triage disclaimer opens every comment autopilot posts to a tracker**, on
a claim, a close and a park alike — a park applies a triage state role, so
autopilot's tracker writes are triage writes. Verbatim, per
`SKILL.md` in the `triage` path resolved in Step 0:

```
> *This was generated by AI during triage.*
```

## Circuit breakers

**Per-ticket rules** end one ticket; the run goes on:

- **A ticket that stops converging or reaches its cycle cap** → **park** — the
  cycle rule over **The gates**.
- **Scrap evidence** → **decide**, even after a repair — the scrap rule in
  **Review**.
- **A ticket off the frontier since the survey** → **skip**, or **decide** if
  it has landed — the **Frontier** gate.

**Run halts** stop dispatching and go straight to the report → **halt**:

- **Three consecutive parks.** Something upstream is wrong (a stale spec, a
  broken suite, a bad assumption) and more agents will not find it. Re-read the
  goal and report.
- **A red baseline before you start**: the suite, and **Prove** where the repo
  has its skill, both run by the driver at run start, before the first claim.
  The baseline must be green, or "green" means nothing afterwards.

## Step 4 — Report and batch

One report, at the end. A run that halted opens with the breaker that tripped;
a run under `--cycles N` states the cap in force.
The first five buckets are the **Outcomes** table's:

- **Closed** — ticket, commit, the gate verdicts
- **Parked** — ticket, what failed, the evidence, what you tried
- **Decide** — every decision ticket, as one batched `AskUserQuestion` set, each
  with your recommended answer and its one-line reasoning, so a round of
  answers resolves many tickets in one sitting
- **Go-ahead** — the irreversible queue, each with what it would do and the
  exact command, awaiting an explicit yes per item
- **Skipped** — ticket, and the claim, hold or blocker that took it since the survey
- **Frontier now** — workable tickets the run did not reach: what the next run
  would pick up
- **Findings** — what the run learned about its own inputs: a conflict an agent
  reported under evidence supremacy, a ticket that stated something false, a
  missing edge an implementer hit, a judgement-call smell `code-review` raised.
  A parked ticket is work waiting for a human; a finding is an observation
  waiting for nobody — it is recorded, not assigned.

A run is complete when every workable ticket sits in exactly one of the six
ticket buckets; findings are not tickets and sit outside that count.

## Resuming

State lives in the tracker, not in context, so autopilot is resumable by
construction: re-running recomputes the frontier and continues. A long run that
exhausts its window is expected — report what closed and the user re-invokes.

A run that ends mid-ticket leaves a claim behind. `bin/frontier` marks those
`CLAIMED … claimed by an earlier autopilot run — resumable`, which is the only
kind of claim you may take back, and even then not silently:

- **Resume it** only after checking the ticket is genuinely idle — no
  uncommitted work in the tree, nothing landed for it. Say in the report that
  you resumed an earlier claim and on what evidence.
- **Before resuming, check the claim comment (local: `## Comments`) for a
  quoted yes.** If one is there, the ticket came through **go-ahead, after
  yes**, and **Security** runs on it.
- **Continue the cycle count** from the verdict record's `cycle: k/N` and its
  history of misses, per the cycle rule in **The gates**; never restart it.
  The current run's cap applies to the recorded `k`, so a recorded `k` at or
  above the cap means the next miss parks.
- **A claim without the marker is the user's.** Leave it, whatever the assignee
  says.
- **Unsure whether it is idle? Report it instead.** A stale claim left alone
  costs one line in the report; taking a live one costs a collision.
