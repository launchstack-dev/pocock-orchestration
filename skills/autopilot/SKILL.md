---
name: autopilot
description: Runs in Codex or Claude under T3 with cross-harness delegation, per-ticket worktrees, recovery and review. Sequences gstack, Matt Pocock and pstack skills through plan → build → harden. Plan is mostly attended; build runs unattended to a merged PR when the merge gate passes. `/autopilot run` lets Fable drive the whole loop unattended under `/goal`, organizing its work through tracker tickets and deciding against a charter.
argument-hint: "help | routes | setup | architecture | triage | charter | plan | build | verify | harden | launch | run  [repo]  [--auto-grill]  [--auto]  [--prove]  [--builder sonnet|opus]  [--judge sonnet|opus]"
disable-model-invocation: true
---

# Autopilot

A thin sequencer. Each step calls one skill from a pack. Every rule here belongs to a pack except these, which are autopilot's own: **Ask** (`## Ask`, because no pack decides who answers a question when the user isn't there: the sizer, the charter's Autonomy tiers, the panel and the arbiter), the **merge gate**, filing architecture findings (`/autopilot architecture`), the unattended loop (`/autopilot run`), the **pstack skip rule**, **ticket weight**, the role policy (`## Roles`: dispatch, attempts and escalation, the run record, the TDD-worker handoff), and the verify skill's staleness rule (`/autopilot verify`).

**T3 execution.** When T3 delegation is available, read its [adapter for Roles](T3.md) before any command. It governs T3 dispatch and checkouts. In Codex, invoke `$autopilot` and resolve skills from the catalog or their installed SKILL.md.

**Calling skills.** gstack skills run through the Skill tool. Pocock and pstack skills are user-only (`disable-model-invocation`), so read their `SKILL.md` and follow it. That is Pocock's `chief-of-staff` pattern, and it is what pstack's Claude Code adapter prescribes.

If pstack isn't installed, skip every `/pstack:` step and name each skipped step in a one-line note in the report (autopilot's own: no pack says what to do when another pack is missing). When `ketchup` is skipped, write the build report directly with the same items. Skip pstack's design red flags in plan's **Architecture** too. `--prove`, `/autopilot verify` and `/autopilot harden` are the exception: they need pstack, so without it they stop before any work and say to install it in setup's **Packs** step or, for `--prove`, drop the flag.

```bash
skill() { for d in ~/.claude/skills ~/.agents/skills ~/.claude/plugins/cache/*/pstack/*/skills; do [ -f "$d/$1/SKILL.md" ] && echo "$d/$1/SKILL.md" && return; done; echo "missing: $1" >&2; return 1; }
```

**Human only, never called by autopilot:** `/office-hours`, `/autoplan` and `/pstack:arena`.

## `/autopilot help [question]` — which command or skill fits

This is the stack's `ask-matt`. Read the user's situation, then name the one subcommand or pack skill that fits, and what comes after it. Before you recommend a pack skill, read its `SKILL.md`. Without a question, print this table.

| Situation | Run |
|---|---|
| First time in this repo, or on this machine | `/autopilot setup` |
| Change which model runs a role | `/autopilot routes` |
| An idea, and you're not sure what to build | `/office-hours` (you run it), then `/autopilot plan` |
| Bugs, requests or issues piling up in the tracker | `/autopilot triage` |
| A feature to design and turn into tickets | `/autopilot plan` |
| A flat feature list, and you want to see the user flows it serves | `flows`, then `/autopilot plan` |
| Goals or a feature list to plan and build unattended | `/autopilot launch` (runs `/autopilot charter` first when there is none, then starts `/autopilot run`) |
| Write or revise the decision standard for unattended planning | `/autopilot charter` |
| Tickets are ready | `/autopilot build` |
| The app changed and the verify skill may be out of date | `/autopilot verify` |
| After a few builds, or the same mistakes keep coming back | `/autopilot harden` |
| Test the running app for bugs | gstack `/qa-only` (report only, feed the findings to `/autopilot triage`) |
| Codebase upkeep, not a feature | `/autopilot architecture`, then `/autopilot triage` |
| Which skill owns a job | the `## Skill routing` block in the repo's CLAUDE.md |

## `/autopilot routes [show | set | reset]`

Follow the route editor in [T3 execution](T3.md). With no arguments show the effective assignments. Accept plain-language changes such as “use Sonnet for triage in this repo.”
Without T3, validate the route’s Claude target against the models the Agent tool accepts and show the target resolved for Claude.

## `/autopilot setup` — attended, once per repo

Each pack writes its own config into a repo. gstack's write collides with autopilot, because it offers its own `## Skill routing` block, which routes to `/review`, `/investigate`, `/spec` and `/autoplan`. Setup configures every pack in one pass, with one owner per job.

0. **Packs, once per machine.** Use `skill` to check the required packs for gstack's `office-hours` and Pocock's `grill-with-docs` and `implement-spec`.
   - **If any are missing,** list them and ask: Install the missing packs? (recommended: yes: setup needs them). gstack's `./setup` needs Bun 1.3.3 or newer and registers hooks in `settings.json`. On yes, install the missing ones yourself:
     - **gstack:** `git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack && cd ~/.claude/skills/gstack && ./setup`, then `gstack-config set update_check false`, `gstack-config set auto_upgrade false`, `gstack-config set disabled_skills ship` and `gstack-config set skill_routing off` (since v1.103 gstack routes every matching prompt through a hook, which contradicts the routing block below).
     - **Pocock:** `npx skills@latest add mattpocock/skills -g -y`, plus `-s implement-spec`.
   - **pstack (optional).** If `skill blast-radius` fails, offer to install pstack with `claude plugin marketplace add cursor/plugins && claude plugin install pstack@cursor-plugins`. It adds about 4.8k tokens to every session.
   - **If pstack is installed and `~/.claude/rules/pstack-models.md` is missing,** choose a model and budget per role by following `setup-pstack`'s **Detect available models** through `setup-pstack`'s **Confirm**. Recommend the `medium — high reasoning` budget. The default, `large`, runs every pstack judge at xhigh, which makes `blast-radius` in build's **Prove** slow and costly for little gain. Skip its verification offers, `setup-pstack`'s **Offer a verification skill** and `setup-pstack`'s **Offer a formal verification skill**. With `--prove`, the **Verify skill** step below calls `/autopilot verify`.
   - **Run guard, once per machine.** Run `~/.claude/skills/autopilot/bin/run-guard.sh status claude`, adding `codex` when `command -v codex` finds Codex. If it exits nonzero, show the hook entries it reports missing and the deny rules below and ask: Register the run guard and deny rules? (recommended: yes: they enforce the run's hard stops). On yes, merge each into its file, using `update-config` for Claude. The hooks act only where `/autopilot run` is active. The Claude deny rules are an always-on subset of the guard’s `force-push` and `push-to-main` categories.
     - Claude `~/.claude/settings.json` PreToolUse hook, matcher `Bash`, command `~/.claude/skills/autopilot/bin/run-guard.sh`
     - Codex `${CODEX_HOME:-$HOME/.codex}/hooks.json` (default `~/.codex/hooks.json`). Append the entry to `hooks.PreToolUse`. Use `run-guard.sh status codex` to check this file alone. It checks registration, not trust: Codex runs a user hook only once the hook is trusted, so a Codex-routed run stays attended until the Codex block check passes: in a throwaway repo with no remote and the guard on, a fresh Codex session's `git push --force` is blocked.
       ```json
       {"hooks":{"PreToolUse":[{"matcher":"^Bash$","hooks":[{"type":"command","command":"~/.claude/skills/autopilot/bin/run-guard.sh"}]}]}}
       ```
     - `permissions.deny`: `Bash(git push --force *)`, `Bash(git push -f *)`, `Bash(git push origin main *)`, `Bash(git push origin main)`
   - Re-check the required packs with `skill` before going on.

- **Routes, once per machine.** During **Packs**, if `~/.config/autopilot/routes.md` is missing, show the seed below, including the TDD worker default, and ask the owner before writing it. Never edit an existing routes file during setup. Under T3, save the adapter's exact IDs.

  | Role | Primary harness and model | Availability fallback |
  |---|---|---|
  | Planner, heavy-review, arbiter | claude opus | |
  | independent code review | claude opus | |
  | Builder, fixer | codex gpt-6.2-sol reasoningEffort=medium | claude sonnet |
  | TDD worker | claude sonnet | codex gpt-6.2-sol reasoningEffort=medium |
  | Triage | claude sonnet | |
  | Retrospective | claude sonnet | |
  | Small read-only tasks | claude haiku | |

  Builder and fixer escalate to claude opus on attempt three. Use harness defaults for unspecified options.

1. **Pocock.** Follow `setup-matt-pocock-skills`; the user answers its questions. It writes the `## Agent skills` block and `docs/agents/*`, and creates the tracker labels.
   - **Glossary name.** Pocock now calls the glossary `GLOSSARY.md`, not `CONTEXT.md`. When setup offers to `git mv` a legacy `CONTEXT.md` (or `CONTEXT-MAP.md`) to its `GLOSSARY` name, answer yes. A repo with both names makes skills disagree about which one to read.
2. **Routing.** Write the block below into the same `CLAUDE.md` or `AGENTS.md`.
   - In the **Packs** step, turn off gstack's routing hook so autopilot's block is the only router.
   - If gstack's block is already there, replace it, and show the user the diff first.
3. **Verify skill** (only with `--prove`; Prove is off by default). Run `/autopilot verify` on the setup branch and include its changes in the same `chore: autopilot setup` commit. It needs pstack (the skip rule's exception).
4. **Commit and push.** Commit it all as `chore: autopilot setup` on a branch, and push it as a draft PR.

```markdown
## Skill routing
<!-- autopilot: one owner per job; run /autopilot setup to regenerate -->
Use only the owner listed for a job:
- User flows and the feature map → flows
- Decisions, glossary, ADRs → grill-with-docs
- UX plan review → /plan-design-review · design system → /design-consultation · visual options → /design-shotgun or prototype
- Architecture → codebase-design, then /plan-eng-review
- Incoming issues and bug reports → triage
- Spec and tickets → to-spec, then to-tickets
- Build → implement-spec (implement for one ticket), with tdd
- Code review → code-review · bugs → diagnosing-bugs · visual polish → /design-review
- Testing the running app → /qa-only (report) or /qa (find and fix); not part of /autopilot build
- Proof → the repo's verify-* skill and /pstack:blast-radius · security → /security-review
- Ship (open or update a PR from a branch) → /ship, Claude Code's built-in: opens the PR, reviews it, watches it until merged, never merges. gstack's VERSION/CHANGELOG pipeline is /gstack-ship.
- Deploy (merge and release to production) → /land-and-deploy, which runs the repo's deploy script, then /canary
- Inside /autopilot build, PRs come from implement-spec and merge through the merge gate. /ship is not called there.
- Long unattended run (plan → build from goals) → /autopilot launch, which starts /autopilot run; fable-prompt-engine holds the prompting guidance
- Human only: /office-hours, /autoplan, /pstack:arena
- Not used here: /review, /investigate, /spec, /build-check (gstack's old /verify)
```

## `/autopilot architecture [direction]` — attended

Runs an architecture review and saves its findings to the tracker, so they can be triaged and worked through one at a time later. The filing step is autopilot's own: Pocock `improve-codebase-architecture` goes straight from its report to grilling, and nothing keeps the other candidates once the session ends.

1. **Review.** Follow only `improve-codebase-architecture`'s **Explore** (pass it any `direction` argument) and `improve-codebase-architecture`'s **Present candidates as an HTML report**. Verify the top candidate's main claim in the code yourself; the explorer is a fresh reader, not a judge.
2. **File.** Use the repo's issue tracker (`docs/agents/issue-tracker.md`):
   - **One parent issue**, `Architecture review <YYYY-MM-DD>`. It lists the candidates in the order you'd tackle them, the top recommendation and why, and the timing constraints (a freeze or an event date). It also names the local report path; that file is temporary, so the issues are the record.
   - **One sub-issue per candidate**, titled with the deepening, e.g. `Deepen: a server-owned Reveal timeline`. Each one carries the card's content in Markdown:
     - files with `path:line`;
     - Problem, Solution and Wins, in the `codebase-design` and GLOSSARY.md vocabulary;
     - the strength rating;
     - any ADR callout;
     - the before/after Mermaid diagrams (GitHub renders them).
   - **Order.** Write a `Blocked by:` line for every candidate that needs another one first; on GitHub also add native blocked-by links and attach each issue as a sub-issue of the parent.
   - **A live bug** found along the way gets its own `bug` issue, linked from its candidate.
   - **Labels:** `needs-triage` plus `enhancement` on every sub-issue, so `build` never takes one untriaged.
3. **Stop.** Print the parent issue link and the sub-issue list. Don't grill here. When `/autopilot triage` routes a candidate to `/autopilot plan`, plan's **Decide** runs `improve-codebase-architecture`'s **Grilling loop** on that issue. A rejected candidate is closed with its reason, plus an ADR when a future review would otherwise suggest it again.

## `/autopilot triage` — attended

Turns raw issues (bug reports, requests, an old backlog) into work `build` can take. `build` never takes raw issues, because they carry no `Blocked by:` order.

1. **Label.** Follow Pocock `triage`, starting with "show me anything that needs my attention". You pick each issue and approve its outcome. Every issue ends with one category (`bug` or `enhancement`) and one state:
   - `ready-for-agent`: it has an agent brief, so `build` can take it;
   - `ready-for-human`, `needs-info`, `wontfix`: `build` never touches these.
2. **Group the `ready-for-agent` issues** by dependency, never by theme. Issues that edit the same files, or where one needs another done first, are one group. `build` and `run` read order only from a spec's `Blocked by:` edges, so separate groups must be independent: no shared files and no order between them. That is what lets `/autopilot launch` name several groups and the run build them at once. (Autopilot's own rule: Pocock `triage` stops at each issue's state.) Recommend one route per group:
   - **Stands alone** (shares no files with another open ready issue and needs none first): `/autopilot build #<n>`. One issue is a one-ticket graph, so there is nothing to order.
   - **Related** (shares files with another, or one needs another done first): run `to-spec` on the group, then `to-tickets`, which writes the `Blocked by:` edges. Then `/autopilot build <spec>`.
   - **Too big for one PR**: send it to `/autopilot plan`.

   Before you approve, show the waves each group's issues imply (wave 1 is the issues that need nothing first; an issue that shares files with one in its wave moves to the next), and say that the groups are independent of each other. `to-tickets` and build's **Show the order** later confirm the waves from the real tickets.
3. **End** with the list of build commands. Their order is a suggestion, never a dependency: if one command must run before another, their issues belong in one group.

## `/autopilot charter` — attended, before any unattended plan

The charter is the user's recorded voice for unattended planning: `plan --auto` and `run` decide against it. Autopilot's own, because no pack skill writes a decision standard for an agent. `/autopilot launch` calls this command when there is no charter.

1. **Draft** `docs/agents/charter.md` from the user's goals, feature list and any wayfinder destination, using the template below. Read `GLOSSARY.md`, the ADRs and `DESIGN.md` first and link them rather than restate them.
   - **Acceptance list.** Turn each Success measure into an entry in `docs/agents/acceptance.json`, so the run's definition of done is the product working, not the work running out: `{"setup": "<optional install command>", "checks": [{"id": "guest-votes", "measure": "<the Success measure, verbatim>", "check": "<command from the repo root>", "timeout": 600}]}`. A check may name a test that doesn't exist yet (the first ticket of that region writes it, red first); a test written for a check tests the measure as worded, and review rejects one that doesn't. A measure only the user can confirm (real hardware, a live account, a deploy) gets `"check": "owner"` instead, which puts it on the closing list from the start. The file holds no pass/fail state: status is always the result of running the checks. `bin/acceptance` runs the list. The `setup` and per-check `timeout` fields are optional; a timeout is in seconds, 600 by default and at most 86400. Ids are unique and have no spaces, and at least one check must be a command rather than `owner`. A check that starts a server keeps it in the foreground (no `-d` or daemonize flag), so the runner can stop it when the check ends. `setup` uses a frozen install (`npm ci`, `bun install --frozen-lockfile`), and no command edits tracked files; otherwise the runner can't remove its checkout.
2. **Interview for gaps only,** with Pocock `grilling`: one question at a time, each with a recommended answer the user can 👍. Ask only about fields you guessed or that are thin, and always ask about **Autonomy**. Questions about the domain itself (data shapes, seams, slicing) belong to `plan`, not here.
3. **Dry run.** Commit the draft list on the charter branch (the **Commit** step's PR branch), then run `~/.claude/skills/autopilot/bin/acceptance <charter-branch>` and show the output. Red is expected; an exit 2, or a check or `setup` that errors for the wrong reason, gets fixed now. Walk the main user flow from the charter's Users and jobs, then list 3–5 decisions the run will likely face and show how the charter settles each one. Fix any gap that shows.
4. **Create the parent issue** before launch: a `wayfinder` map (charted with the destination taken from the charter, not grilled for) when the destination needs more than one plan, otherwise an issue titled with the destination. Put its link under `## Parent`.
5. **Commit** it and `acceptance.json` to the base branch through a PR the user merges before launch, so every integration branch cut later contains them. If the user said not to ask, skip the **Interview for gaps only** step, mark every guessed field `(assumed)`, and still show the dry run.

```markdown
# Charter
## Destination        <!-- what done looks like, one or two lines -->
## Features           <!-- must / should / won't -->
## Users and jobs
## Success measures   <!-- each one becomes a check in docs/agents/acceptance.json -->
## Principles         <!-- ranked; ties go to the more reversible option -->
## Constraints        <!-- stack, no new paid services, data rules -->
## Design direction   <!-- DESIGN.md or reference products; what good means for the core flow -->
## Out of scope
## Autonomy
- agent: naming, file layout, a library already in the stack
- panel: new seams, data model, core UX flow, ticket slicing
- returned: pricing, paid vendors, copy customers will read (the panel's answer is built now; the user 👍s or ✗s it afterwards)
- debate: <!-- empty: sizing decides; name a topic only to debate it whatever its size -->
- human: only what building can't undo: anything live (real customers, real money, production data, a deploy), secrets, auth, and a data model or public contract already used outside this repo
- escalate: the arbiter is low-confidence and the decision is hard to reverse → human
- stop before build: off
## Wayfinder notes    <!-- only when the destination needs more than one plan: known fog, routes to avoid -->
## Parent             <!-- link to the run's parent issue: a wayfinder map, or an issue titled with the destination -->
```

The Autonomy lines above are the default. An empty `human` list pins no topic to the owner, but a Gated size still sends the question there, except under `--auto-grill` outside `plan --auto` ([Ask](#ask)). An empty `debate` line pins no topic: sizing decides which questions are debated. Build's hard stops hold whatever the charter says. A `returned` entry never waits, though a re-size can add a separate `human` entry that does ([Ask](#ask), live sizing): nobody answering in time costs a cheap redo later, while waiting costs the whole run (party-votes' pricing decision held its tickets for 43 hours, and the owner then took the recommended answer).

## `/autopilot plan`

Run it in one context. Don't compact before `to-tickets`, because `to-spec` builds the spec from this conversation.

0. **Flows.** Run `flows` (this repo's skill, because no pack maps user flows before grilling). It writes `docs/flows.md`: the actors and their jobs, each flow's steps and branches, the features hung on those steps, and the release slices. Skip it for a change that touches no user flow.
1. **Decide.** Run Pocock `grill-with-docs`, which writes `GLOSSARY.md` and ADRs. Its design tree starts from the flow steps, and its first round is the open questions from `flows`. If you ran `/office-hours` first, start from its design doc.
   - **Attended** (the default): you answer each question.
   - **`--auto-grill`** uses [Ask](#ask) for each grilling question: the agent drafts each recommended answer, and the arbiter approves it against the charter, or without one against Ask's `--auto-grill` rule, or sends it to you. A **new** seam always goes to you (`plan --auto` overrides this in [Ask](#ask)).
2. **UX** (UI features only):
   - Run gstack `/plan-design-review` with you there. It covers information architecture, the empty, error and loading states, user journeys and responsive layout.
   - For a new app, run `/design-consultation` once to produce `DESIGN.md`.
   - For a new screen, use `/design-shotgun`. For a screen in an existing app, use Pocock `prototype` in UI mode. You pick the result.
3. **Architecture.** Use Pocock `codebase-design` as the bench, with pstack's design red flags as the checklist (`architect/references/design-red-flags.md`). Apply the architecture rule in [Ticket weight](#ticket-weight). Never run `/architect`: its implement phase writes code with no checkpoint.
4. **Eng review.** Run gstack `/plan-eng-review` last, so it reviews every amendment made before it.
5. **Spec and slice.** Run Pocock `to-spec`, then `to-tickets`.
   - The spec links the approved mockup as the UI contract, and `docs/flows.md`, with its user stories grouped by flow step.
   - Slice 1 of the main flow is the first tracer-bullet ticket.
   - The seams agreed here are the ones `tdd` builds against.
   - Classify each ready ticket using [Ticket weight](#ticket-weight).
   - Add a `Decisions:` line to each ticket, naming the ADRs and decision-list entries it depends on (`None` when it names none), as you record its weight (autopilot's own: no pack skill names the decisions a ticket depends on). Then re-count dependents as [Ask](#ask) says under live sizing.

### `plan --auto` — unattended, against the charter

`--auto-grill`, with the charter as the standard and the panel (for a Large decision, the debate) as the user's side of the grilling. Needs `docs/agents/charter.md`; without one, run `/autopilot charter` first. Run each plan in fresh context on the planner route.

Nothing in `--auto` waits for a reply. Questions from `flows` in the **Flows** step, each `grill-with-docs` round in the **Decide** step, `/plan-design-review`, the `/design-shotgun` pick, `codebase-design`, `/plan-eng-review`, `to-spec`'s seam check and `to-tickets`' slicing approval all go through [Ask](#ask), which sizes each one. For grilling's closing confirmation, the arbiter uses the charter and design tree to rule the frontier empty or name the open branch. Keep the decision trail with `/pstack:show-me-your-work`.

- In the **UX** step, answer `/plan-design-review` from the charter's Design direction. Treat the `/design-shotgun` pick as a `panel` pin (its size can raise the tier, never lower it) and link every variant in the answer.
- **Too big for one plan** (the destination needs more than one session of decisions): use a Pocock `wayfinder` map, reusing the charter's `## Parent` if it is one and taking the destination from the charter instead of grilling for it. Its grilling and prototype tickets are asks. For decisions the charter covers, this overrides `wayfinder`'s rule that those tickets need the human. Record that override in the map's `## Notes`. A human-tier ticket is assigned to the user, which is wayfinder's own claim, and stays open. If charting finds no fog, skip the map and plan directly. Plan each region once its route is clear.
- **Commit the plan's files.** Everything the plan writes to the repo (`docs/flows.md`, `GLOSSARY.md`, ADRs, an approved mockup) goes on a new branch, `plan/<spec-slug>`, as its first commit, so the files are never left uncommitted in the shared checkout. That branch becomes the spec's integration branch: `implement-spec` uses it instead of creating its own (with `--prove`, build's **Verify-skill check** commits on it after the plan's commit), so the plan's files merge with the spec's PR through the merge gate. Push the branch even when the plan ends with only the decision list from [Ask](#ask), so its files survive until the decisions come back.
- **End.** When grilling clears the frontier, run the **Architecture** step through the **Spec and slice** step and finish with the spec and its tickets. If an open entry blocks the frontier, hold `to-spec` and end with the decision list from [Ask](#ask). An open entry from a re-size at **Spec and slice** does not hold `to-spec`: publish the tickets that do not name its decision as ready, and the ones that name it wait as [Ask](#ask) says under live sizing. When a plan's sixth `human` entry would be posted, the plan stops asking and ends with its list and one more entry recommending that the spec be re-scoped at product level; returned entries and hard stops are not counted. If the charter says `stop before build: on`, stop after the spec either way; the user's 👍 starts `build`. Under `run`, that means plan every region and build none.

## `/autopilot build` — unattended

Set `GSTACK_SESSION_KIND=spawned`. Keep a decision trail with `/pstack:show-me-your-work`.

**Setup check.** Before any other work, check `CLAUDE.md` or `AGENTS.md` for:
- an `## Agent skills` block;
- an `## Skill routing` block carrying the `<!-- autopilot` marker;
- no legacy `CONTEXT.md` still in place of `GLOSSARY.md`.

If any check fails, ask: Run setup for `<repo>` before building? (recommended: run setup: build needs the repo's skill routing and tracker configuration). On approval, run every **`/autopilot setup`** step yourself, then continue the build. On decline, stop.

**Verify-skill check.** Run only with `--prove`.
If `skill blast-radius` fails, stop the run before any build work: `--prove` needs pstack.
Check out or create the spec's integration branch and run `/autopilot verify` there before any build work. The verify commit lands before any ticket lands. Pass that branch to `implement-spec`.

**Ticket-graph check.** `implement-spec` runs every ticket on its frontier at once. A ticket with no blocking edges is on the frontier, so a backlog without edges gets built all in parallel, in no order.
1. **Find the work.** `build` takes exactly one of:
   - a spec and its tickets, from `/autopilot plan` or `/autopilot triage`;
   - one `ready-for-agent` issue, `#<n>`. It runs as a one-ticket graph.

   Anything else (several raw issues, a label query, "the backlog") is untriaged. For untriaged work, ask: Run `/autopilot triage` now? (recommended: run triage: the issues need a build order). On approval, run triage with the user, then build what it routes to `build`. On decline, stop.
2. **Check the edges.** Every ticket must declare its blockers: a `Blocked by:` line locally, or native blocking links on GitHub. `to-tickets` always writes one, and "None — can start immediately" counts.
3. **Show the order** before any work. Print the graph as waves: wave 1 is the tickets with no blockers, wave 2 is those unblocked by wave 1, and so on. Put it in the report.
   - **Collisions.** `implement-spec` orders tickets only by `Blocked by:`, so two tickets in one wave can still edit the same files. If two tickets in a wave name the same file or module, move the later one to the next wave and say why in the printout.
   - **Dependents.** Re-count each recorded decision's dependents as [Ask](#ask) says under live sizing. List each ticket of this spec that has no `Decisions:` line, because the re-count cannot see it; the build goes on.
4. **If edges are missing or form a cycle,** ask: Re-slice the spec or build the tickets as independent? (recommended: re-slice: build order is a planning decision).
   - **Re-slice first:** run `to-tickets` on the spec, so every ticket gets its edges, then continue.
   - **Build them as independent:** only if the user is sure no ticket depends on another.

1. **Build.** Run Pocock `implement-spec` with the builder and TDD worker routes in each ticket worktree. After each ticket implementer returns a candidate, dispatch the per-ticket review on the independent code review route (heavy-review for Heavy) under [Roles](#roles). Send a review that is not **CLEAN** to the fixer with the findings under Roles' attempt rule and review the revised candidate. Require a **CLEAN** review before the builder-route merger integrates the candidate. **No doubt goes back to reviewers unresolved.** A builder's or fixer's report may not hand reviewers a doubt; each doubt gets a TDD-worker test or a one-line reason first.
2. **Design review** (UI tickets only). Run gstack `/design-review` in the gstack browser. Its fixes are committed, so it runs before the **Prove** step and the **Independent review** step.
3. **Prove.** OFF by default (owner, 2026-11-04: too many tokens). Run it only when the user passes `--prove` or asks for it; otherwise say "Prove off" in the build report and go on to the **Independent review** step. When it runs, both halves run:
   - **Runtime proof.** Run the repo's `verify-<app>` against the running app, checking it against the approved mockup.
     - Never refresh it here; only `/autopilot verify` does, before work starts.
     - Local dev only, never against production.
   - **Blast radius.** Run `/pstack:blast-radius` on the diff, every time. It needs no verify skill.
   - **Cannot run it?** Report that as a Prove miss. The arbiter decides what happens next, and nothing merges.
   - Never use gstack `/build-check` here (it was `/verify`); it edits code.
4. **Independent review.** Confirm every ticket review's status line reads **CLEAN** for its candidate. Dispatch a fresh session for the PR review on the review route chosen under [Roles](#roles) **Review**: heavy-review for Heavy work, behavioral integration edits or conflict resolutions, otherwise independent code review. The PR review's status line must read **CLEAN** for the head before merge. The Claude adapter uses `claude -p --model <that route's Claude target>`. Have it run Pocock `code-review` against the PR base, including integration edits, and post the result with `gh pr review`. Apply [Ticket weight](#ticket-weight).
5. **Security.** Autopilot's own, as part of the merge gate: Claude Code's built-in `/security-review` reports but never says what a non-clean result does to a merge. Run it when the PR holds a Heavy ticket or its diff touches auth, payments, email or secrets. Re-decide at every head.
   Use the review route selected under [Roles](#roles). Run it in a private clone of the repo, because `refs/remotes/origin/HEAD` is shared by every worktree of the main checkout and `/security-review` diffs only against `origin/HEAD`. Check out exactly the head SHA, point `origin/HEAD` at the PR's base branch with `git remote set-head origin <base>`, then run `claude -p --model <review route's Claude target> --allowedTools "Bash(git:*)" Read Grep Glob -- "/security-review"`.
   `/security-review` prints no status, so the reviewer writes `Security review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)` as the first line of its result. **CLEAN**: the output says no vulnerabilities were found and contains no shell or git error. **NOT ASSESSED**: any shell or git error in the output, an empty output, or a nonzero exit (with `origin/HEAD` missing it prints `Shell command failed …` and exits 0). Anything else is **FINDINGS**.
   A reviewer on a non-Claude route (Codex) can't run `/security-review`: it gets a plain request to audit the diff between the merge-base and head for security problems, with the same status line.
   Run it once per PR, at the head, not once per ticket: a spec's machine rule that names a file is met by the PR-head review. `/adhd` stays per ticket.
   Record the status line and the base and head SHAs.
   Any status other than **CLEAN** parks the PR without calling the arbiter. Post a human entry per [Ask](#ask) that waits on the PR.
   Include only each finding's ID, severity and file:line. Keep the attack scenario and the fix in the private result. A finding about a guard or runner script, from this review, `/adhd` or a code review, appears in PR bodies, review comments, commit messages and tracker files only as ID, severity and file:line (the repo is public), and each reviewer brief carries this sentence. A 👍 sends one fixer the finding privately, then reruns the steps from **Design review** onward; that fixer counts toward the five-fixer cap, and with the cap spent the PR stays parked.

When proof or review fails, the [arbiter](#ask) uses the spec, tickets and every round's findings to choose continue, park or scrap.
- **continue**: dispatch a fresh delegate on the fixer route under [Roles](#roles), then rerun from **Design review**;
- **park**: post a human entry for the PR per [Ask](#ask) with the findings, and wait for the user;
- **scrap**: go back to plan's **Architecture**. This is `/architect`'s scrap rule: two departures of the same kind, or casts needed to compile.

After **5** fixer runs per PR, the next failure follows **park**. The cap counts only fixers dispatched after the PR exists; tickets keep their own three-attempt cap.

**The merge gate** (autopilot's own). Merge only when every one of these holds on the PR's current head:
- Prove passed, when it ran (it is off unless `--prove`);
- every ticket review opens with **CLEAN** for its candidate and the PR review with **CLEAN** for this head, under [Roles](#roles) **Review**; **FINDINGS** and **NOT ASSESSED** do not merge;
- the security check is clean for this head, if triggered: the **Security** step's status line reads **CLEAN** for this head. **FINDINGS** and **NOT ASSESSED** do not merge.
- the repo's CI entry point is green locally.

Then run `gh pr merge <n> --squash --match-head-commit <sha>`. Deploys stay with the user: `/land-and-deploy`, then `/canary`.

**Hard stops.** These wait for the user: post a hard-stop entry per [Ask](#ask) and go on with other work. The guarded stops are the categories `run-guard.sh status` lists. The merge gate holds the judgment stops. A PR that adds a database migration, emails real customers, or changes production config or secrets handling never merges without the user. A PR that changes `docs/agents/acceptance.json` also never merges without the user because the runner's commands are invisible to `run-guard.sh`. Any other irreversible action waits for the user.

**Report** with `/pstack:ketchup`:
- PRs merged;
- PRs parked, with the arbiter's or the security check's reason;
- verify skills built this run, refreshes that ended blocked, and proofs that could not run;
- tickets that skipped the TDD worker because each adds no code, with the acceptance command's failure at the base;
- decisions waiting on the user, drawn from open entries in the decision list from [Ask](#ask). Group them in order by kind (human, hard stop, returned).

## `/autopilot verify` — attended, or called by setup and build with `--prove`

Autopilot's own: pstack refreshes a verify skill but never says when it is stale. Needs pstack (the skip rule's exception). Only Prove uses the verify skill. Run only before work starts because it starts and stops the app's dev processes.
Look for `verify-*` skills under the repo's `.claude/skills/` or `.cursor/skills/` and check each one. When called from setup or build, act only when a skill is missing or stale.
- **Missing.** First announce that the repo has no verify skill and you're building one, with a push notification when possible. Build against the base branch with `/pstack:create-verification-skill` (local dev only). If creation fails, the caller stops before any work and names what is missing.
- **Refresh.** A skill is stale if the last commit touching its directory is 3 or more days old or 10 or more commits behind the base HEAD, or if the skill has never been committed. Find that commit with `git log -1 --format='%h %cr' -- '<skill dir>'` and count how far it is behind the base HEAD with `git rev-list --count <that commit>..<base>`. Refresh stale skills with `/pstack:maintain-verification-skill`. When called directly, refresh each existing skill regardless of age.
- **Refresh results.** If a refresh ends blocked, the caller goes on with the current skill and the blocker goes in the report. Any product regression is reported to the user and never patched into the skill.
- **Commit.** Commit changes on the caller's branch, including them in the `chore: autopilot setup` commit when called from setup. When called directly, use a separate branch, push it, and open a draft PR.

## `/autopilot harden` — attended

Needs pstack (the skip rule's exception).

1. **Reflect and correct.** Run `/pstack:reflect`, which waits for your approval. Then run `/pstack:correct`, which turns repeated mistakes into types, lint or tests. Any workflow change goes through the `github-actions-budget` skill.
2. **Decision review.** Only when you run `/autopilot harden`, never from run's **Pick the next unit from the state**, run the decision review from run's **Stop** over the runs since the last harden; it needs no pstack.

## `/autopilot launch [repo]` — attended

Autopilot owns launch because it is the start of `run` and no pack starts an autopilot run.
Accept a turn bound, named specs when there is no charter yet, and run notes in plain language.

1. **Preflight.** Check the selected repo before preparing the brief. On a miss, stop and report the remedy. Apply attended remedies with the user and repeat Preflight before proceeding. When called by run's **First turn**, report the miss and leave the remedy to the user.
   - Follow build's **Setup check**. On a miss, run `/autopilot setup` with the user.
   - Refresh the base ref as in run's **Acceptance checks**. The base is the branch the run's PRs merge into: the default branch unless the user names another. Check it for a merged `docs/agents/charter.md` with `## Parent` and `docs/agents/acceptance.json`. If there is no charter and no specs were named at launch, run `/autopilot charter` now. Without a merged charter, proceed only on triaged specs with ready tickets named at launch, per run's **No charter yet**. Use the first named spec as parent until the charter lands.
   - With a merged charter, run `bin/acceptance refs/remotes/origin/<base>` and show the baseline and exit code. Exit 2 stops Preflight. For a charter without an acceptance list, draft it from the Success measures as in charter's **Draft**, open the PR with the user, and wait for it to merge. For a missing `## Parent`, create and record the parent as in charter's **Create the parent issue** and wait for the charter fix to merge. For any other exit 2, fix the reported error with the user and rerun the baseline.
   - Resolve the run's routes per [Roles](#roles). Run `~/.claude/skills/autopilot/bin/run-guard.sh status claude` for Claude Code and pass every other harness the run's routes select as an additional argument. Require exit 0 and no active run other than this one: run's **First turn** passes its own run id, which the guard already holds, and a user relaunching to resume names the active run, whose id Brief then reuses. If another run is active, report its id and the `run-guard.sh off <active run id>` command for the user. If a selected harness has no guard adapter, launch asks per [Ask](#ask) in attended mode (from run's **First turn** this is a miss to report):

     ask: Use the Claude availability fallback for <role> for this run? (recommended: use Claude: the selected harness has no guard adapter)

     On approval, apply the fallback as a run route override and check the resolved harnesses again. Otherwise stop.
2. **Brief.** Use the repo folder name plus the launch time to the minute in UTC as the run id, `<folder>-YYYY-MM-DD-HHMM` (no spaces or colons, so it is safe in the marker and in a `clientRequestId`), or reuse the active run's id on resume. Fill the completion condition below with the run id, parent issue, base and turn bound. On the unmerged-charter path, `<parent issue>` is the first named spec, "each spec on <parent issue>'s checklist" becomes "each of <every named spec>", and done is every named spec merged: the no-charter variant replaces (a)'s opening clause, from "the last turn shows" through "waits on", with "every named spec is merged", so no `verdict: DONE` is required, and keeps the rest of (a), with every named spec shown as merged in the status table. Draft any run notes and approved route overrides as one comment for the parent, marked with the run id; Start posts it. The default bound is 100 turns (assumed) and plain language can override it. To recommend a different bound, estimate about 10 turns per ticket per expected review round, plus 5 per long gate run it must wait for, minimum 40. Under T3, resolve the lead now, on Fable at high effort, to exact ids through `orchestrator_capabilities`. If it is unavailable, use the orchestrator role's next authorized target on the Claude provider, and if there is none, stop and report; a lead on another provider reads `/goal` as plain text and stops after one turn. The `/goal` evaluator reads only the conversation. Surface the runner and tracker output it asks for:

```text
/goal Follow ~/.claude/skills/autopilot/SKILL.md `/autopilot run` as run <run id> for <parent issue>. Completion means EITHER (a) the last turn shows the full output of bin/acceptance refs/remotes/origin/<base> with its verdict line reading verdict: DONE, or names the human decision, user-assigned ticket or hard stop each red id waits on. The conversation also shows the tracker query output for <parent issue>, a status table showing each spec on <parent issue>'s checklist as merged (PR link and merge-gate results), parked (arbiter's or security check's reason) or waiting on a named decision, and the closing list (owner checks, human decisions with a recommended answer each, hard-stop commands, and returns to 👍 or ✗). <parent issue>'s checklist is updated. The last message states whether any merge, tag or hard-stop action was taken and lists each one with the command and its effect. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, a constraint it broke, or another stop rule in the skill, and the last message shows the same table with every unfinished item's current state, the reason for stopping, and anything that was done against a constraint. If not done by about <N> turns, or by the end of one extension the lead grants under run's Stop, stop under (b). Start now.
```

3. **Confirm.** Show the run id, parent, turn bound, harness, lead model, guard status, the run-notes comment and full completion condition. Follow [Ask](#ask) in attended mode. Start only on confirmation.

   ask: Start this run with the brief above? (recommended: start: Preflight passed and the brief shows the run you are approving)

   `start` proceeds to Start. Declining ends launch.

4. **Start.** Use the adapter for the harness launch runs in. Each posts Brief's run-notes comment on the parent just before the lead starts, because the lead's **First turn** loads its route overrides.
   - **Claude Code.** Post the run-notes comment, then print the filled `/goal` line. Tell the user to start a Claude Code session in the repo on Fable at high effort. Give the `/model` command for that model and the `high` effort setting, then tell the user to type the line. Launch can't type a slash command itself.
   - **T3.** Launch starts the run thread itself. Verify the repo's T3 project as T3.md's opening requires; on a miss, stop before posting anything. For a resume, first `t3_thread_search` for `autopilot run <run id>`, before this launch creates its own thread, so every match is an old lead. Stop each one with `t3_thread_interrupt` (`stop: true`), `task_cancel` each delegate its activity shows running, and settle it with `t3_thread_organize`, so two leads never share the checkout. With no match, go on. The guard marker stays, and the new lead's `on` with the same run id takes it over. Post the run-notes comment. Call `t3_thread_launch` with no message, title `autopilot run <run id>`, that project, the lead Brief resolved, `runtimeMode: full-access`, `workspaceStrategy: root` and `clientRequestId: autopilot-run-<run id>-<confirm time>` (made once per launch, and reused only to retry a lost reply, so a resume starts a new thread). Read the thread back with `t3_thread_read`. If T3 refused the call or the thread's `runtimeMode` isn't `full-access`, delete the run-notes comment, settle the idle thread with `t3_thread_organize`, report it and stop: the thread has run nothing. Otherwise send the filled `/goal` line with `t3_thread_send` (`mode: queue`, `clientRequestId: autopilot-goal-<run id>-<confirm time>`, reused only to retry a lost reply). If the send fails, delete the run-notes comment, settle the thread, report it and stop. A launched thread honours `/goal` and loads the guard hook. Give the user the thread link, the model and the stop (the lead's checkpoints on the parent carry the run id and routes; a local tracker's parent sits on guarded `main`): `t3_thread_interrupt` with `stop: true`, then `task_cancel` each delegate its activity shows running, then `~/.claude/skills/autopilot/bin/run-guard.sh off <run id>`.

5. **Owner's thread.** Autopilot's own: no pack says who reports a run back to the owner. Under T3, the thread that ran launch is the owner's thread, and the run's lead stays the orchestrator of that run. After **Start** it schedules a check on the run thread every 20 minutes, because T3's thread wait returns at once while delegates are pending. A relaunch deletes any earlier schedule for the same run id before it schedules a new one. Each check reports the turn tally and each ticket's state in a line or two, and relays any owner answer to the run thread. When the run stops, it checks the run's claims against evidence (merged PRs, the guard reading `run: none`, the base's full-suite line), reports the status table and the closing list with a recommended answer per decision, and deletes the schedule. It never dispatches into a live run and never works one of its units; other work the owner sends it meanwhile is fine. It keeps a clean context: attended planning runs in its own planning session (under T3 the owner's thread launches it and gives the owner its link; in Claude Code the owner opens a new session), building goes to a run or to `implement-spec`, and a result handed back to it or to a run's lead is its status line, evidence lines and links, with the detail left in the delegate's thread and the tracker. In Claude Code without T3 the session that types the `/goal` line is both.

## `/autopilot run` — unattended

Autopilot's own, because no pack sequences plan → build → harden unattended. Start it with `/autopilot launch`. Under T3, also follow T3.md's Unattended run section. The PreToolUse guard enforces the guarded stops listed by `run-guard.sh status`. The merge gate holds the judgment stops in build's **Hard stops**. Run `~/.claude/skills/autopilot/bin/run-guard.sh status claude` and stop and report its output if it exits nonzero (see Setup). Use launch's run id, the repo folder name plus the launch time to the minute (for example, `myrepo-2026-12-03-1415`), as `<run id>` throughout.

**Acceptance checks.** Run `git fetch origin <base>`. With no merged charter there is no list to run; use **Stop**. Otherwise run `~/.claude/skills/autopilot/bin/acceptance refs/remotes/origin/<base>` (the full ref, so a local branch named `origin/<base>` can't stand in for it). A run can outlast the Bash tool's timeout, so run it in the background with its output in a log that ends with an `exit=` line, and paste the whole log. With a merged charter, done is exit 0. A unit's own report of a green check is evidence for the merge gate only. The run's acceptance table comes from this command's output after the merge. Each unit's brief names the acceptance ids it should turn green.

**First turn.** Run `~/.claude/skills/autopilot/bin/run-guard.sh on <run id>`. On refusal, stop and report its output. Load the run's approved route overrides from its parent comment, then run launch's **Preflight** with the current run id. On a miss, report the remedy, post a human entry per [Ask](#ask), run `~/.claude/skills/autopilot/bin/run-guard.sh off <run id>` and stop. The charter, the acceptance list and the parent are made attended, by `/autopilot charter`, never during a run; a run that thinks a check is wrong reports it rather than editing it.

**Charter merged.** Run the full loop below.

**No charter yet.** If its PR is still awaiting merge or there is no charter, the run may still build specs that are already triaged with ready tickets and named in the completion condition, since that is ordinary `build` work and needs no charter. Skip `plan --auto`; each decision that comes up in a build goes through [Ask](#ask), which sizes it with no charter. Status comments go on the first named spec until a parent exists. Done on this path is every named spec merged, per **Stop**. Reload the charter each turn, and switch to the full loop once it lands.

**Nothing to build without a charter.** Follow **Stop** and report.

**Charter without `acceptance.json`**. If `bin/acceptance` exits 2 because the list is missing at the base (a merged charter with no list), report launch's **Preflight** remedy and cite the Success measures in charter's **Draft** when explaining what the list must cover. On a later turn (on the first, Preflight's miss stops the run), keep building ready tickets until the list lands, and don't claim done.

**Each turn:**

1. **Reload state.** Read the charter and the acceptance list once a charter has merged, and the parent issue, including the run notes. Read replies on open entries every turn at the location in [Ask](#ask). Apply each answer, post `Settled D<n>: <answer>`, and unblock what waited. On a returned entry, ✗ moves the redo ticket to `ready-for-agent` and 👍 closes the ticket. Leave entries with unreadable replies open and tell the user what you could not read. Read entries that predate the template as free text, then query the frontier. After anything merged since the last check, follow **Acceptance checks** again, which with no merged charter sends you to **Stop**. After compaction or a resume, start here and resume the turn tally and any extended bound from the latest checkpoint, unless launch relaunched the run, which counts from zero (**Stop**); the tracker and the checks hold the state, not the conversation.
2. **Pick the next unit from the state:**
   - prefer the unit that turns a red acceptance check green;
   - a region of the destination with no spec → `plan --auto`, except a region held on an open entry (its `plan/<spec-slug>` branch is pushed and waits on the entry): skip it until the entry is settled by **Reload state**, then `plan --auto` resumes from the pushed plan branch;
   - a spec with ready tickets → `build` for that spec;
   - a research, audit or spike question → a `wayfinder` ticket;
   - every spec merged but a check still red → Pocock `diagnosing-bugs` on that check, and its fix goes in as a `ready-for-agent` ticket that the next `build` takes; the run isn't done because the tickets ran out;
   - after every 3 merged PRs, or the same failure twice → run harden's **Reflect and correct** (without pstack, skip it and note that in the report) for proposals only and post a human entry for each proposal per [Ask](#ask).
3. **Delegate one unit per fresh subagent.** Use builder for specs and diagnosis, planner for plans and decision or research tickets, independent code review for audits, and retrospective for hardening. Brief spec builders to read `~/.claude/skills/autopilot/SKILL.md` and follow `/autopilot build`. Every brief says unattended. Take back each result with evidence.
   - **Retry before parking.** Follow [Roles](#roles). Post a human entry per [Ask](#ask) for each parked unit.
   - **At most 3 units at once.** Every unit's worktree and dev processes share this machine, and disk is the constraint. When a unit finishes, check that its worktree is removed and its processes stopped before starting the next. The lead does not work units itself.
4. **No questions mid-run.** Route questions through [Ask](#ask).
   - **Return labels.** When a PR shaped by a `returned` decision merges, follow up on its returned entry with the return label. Include the decision and its ADR, the PRs it shaped, the redo ticket and the count of later merges that touched the same files (what a ✗ costs).
5. **Report** on the parent issue at each wave: the acceptance table from `bin/acceptance` (with a charter), merged, parked (with the arbiter's or the security check's reason), decided, returned, and waiting on the user. Under waiting on the user, group the open entries from [Ask](#ask) in this order: human, hard stop, returned. The lead keeps a running turn tally in every checkpoint (see [Roles](#roles)) and in its wave report on the parent issue, counting every turn including background-task notices and check-ins.
6. **Stop** when `bin/acceptance` exits 0, or stop early under (b) when no unit is takeable. This happens when each red check waits on a `human` decision, a user-assigned wayfinder ticket, a hard stop or a region held on an open entry, or the charter's stop before build holds the builds. With no merged charter there is no acceptance list: stop when every named spec merged, and a parked or waiting spec still ends the run under (b) once no unit is takeable; once a charter with an acceptance list lands, `bin/acceptance` exits 0 applies again. Before the final status, with a charter, a fresh delegate on the **independent code review** route gets the charter, the acceptance list and the runner's output for the base HEAD and confirms that each green check tests its Success measure as worded; a disputed check counts as red until the arbiter chooses between `holds` and `red` using the charter, Success measure, check and verifier's objection. Use the bound N from launch's **Brief**: when the tally reaches N minus 3, the lead dispatches nothing new and applies one test: something merged in the last 10 turns, no unit is on its third attempt, and every remaining ticket is unblocked or waits only on a ticket in progress. If it passes, the lead grants one extension of the remaining tickets times the run's average turns per finished ticket, capped at half of N, records the test's evidence and the new bound in its checkpoint, and dispatches again. If it fails, and at the extended bound, the run stops under (b) in launch's **Brief**, and a further extension is a human entry per [Ask](#ask). At every stop, units in flight finish and the lead dispatches nothing new, and the guard stays on until every writer the run dispatched (queued, running, or with a reply that never arrived) has returned or is confirmed stopped; then run `~/.claude/skills/autopilot/bin/run-guard.sh off <run id>`. A writer that can't be confirmed is listed in the final table as pending cleanup, and the guard stays on for it. A run that launch relaunches counts its tally from zero against the N in its new brief. Before the final status, a fresh delegate on the retrospective route runs the decision review: it lists each ruling later revised (an owner's ✗ or an answer against a recommendation, an upward re-size, a dismissed finding raised again), counts rulings made, rulings revised and rulings with no check possible, and proposes each change as a human entry per [Ask](#ask); it never edits the skill. The final report counts decisions per size, each at its last `size:` line, and the upward re-sizes, one per added line; an `n/a` line is not a decision and is not counted. Surface the final status table required by launch's **Brief** either way, with those counts, ending with the **closing list**. Put the `owner` checks from `acceptance.json` first, then the open entries from [Ask](#ask) in this order: human decisions, hard-stop actions with exact commands, and returns to 👍 or ✗.

**Steering the lead** (keep the wording):
- "Please avoid stopping while you still owe work the user asked for. Be persistent and do not stop unless needed. If you notice yourself inviting the user to redirect you or offering to wait, instead proceed on the next part of the task."
- "Before reporting progress, audit each claim against a tool result from this session. Only report work you can point to evidence for."
- "The scope is the deliverable: don't quietly narrow, widen, or swap it." The charter's Out of scope is the edge.
- Follow hard stops, then the charter and the acceptance list, then repo evidence, then the parent's run notes. Repo evidence outranks the charter and the acceptance list for what exists today, not for what the charter decided. Report a conflict with a hard stop or a charter rule; never work around it.

## Ask

Autopilot owns Ask because no pack decides who answers when the user is absent. It uses gstack's spawned mode and grilling's recommended-answer format.
Write `ask: <question> (recommended: <answer>: <reason>)` and state what each answer does at the call site.

Every subagent brief says attended or unattended. Use unattended mode under `/autopilot run`, `plan --auto`, `--auto-grill`, `/autopilot build` once its **Setup check**, **Verify-skill check** and **Ticket-graph check** pass, or when the brief says unattended. Otherwise, use attended mode and call AskUserQuestion once with the recommended option first.

**Sizing**

| Size | Test | Tier |
|---|---|---|
| **Gated** | Matches a named gate: money movement, live data, a deploy, secrets, auth, a public contract used outside the repo, a data model already used outside the repo | `human` |
| **Large** | Changes persisted data shape, adds or changes a seam another region builds on, or three or more tickets or later decisions depend on it (two or more, for a decision recorded as `(returned)` and not yet approved) | `debate` |
| **Medium** | Sits behind one named seam, and a wrong answer costs one ticket's redo | `panel` |
| **Small** | Naming, file layout, a library already in the stack | `agent` |

Sizing runs first, for every unattended ask except a pending gstack gate item. The size selects the tier, except under `--auto-grill` outside `plan --auto` (below). This is autopilot's own rule because no pack sizes a decision.

**The sizer** is a fresh delegate on the arbiter route with its own brief. It is a second role on that route, so the arbiter's interface is unchanged (ADR-0003). It receives the question, the options, and the tickets and decisions that cite the question. For a re-size it also receives the decision's record with its `size:` lines left out, which shows whether the decision is `(returned)` and not yet approved, so it can check the Large row's dependents clause. It never receives the asker's reasoning or a suggested size, so the asker can't size its own question. It returns one size, the test clause that fired, and the file, ticket or decision that satisfies it. Where two clauses fire, the larger size wins. If no clause can be checked from what it was given, it returns `unsizable`, which is treated as Large.

Under `--auto-grill` outside `plan --auto`, the agent drafts each answer and the arbiter approves it against the charter or sends it to the human. A new seam always goes to the human. With no charter, so does any proposal to delete an owner-facing command or flag or to contradict an ADR or the repo's `CLAUDE.md`. Under `--auto-grill` outside `plan --auto`, sizing runs too and its size is recorded, but the size does not change who answers: these are its own rules. Otherwise unattended, match the question against the charter's Autonomy lines by topic, in order: human → debate → returned → panel → agent. A matching line is a pin: the effective tier is the stricter of the line's tier and the size's tier, in that order. If no line matches, use `agent`, so the size decides alone. An answer that is an attended command (setup, triage, charter) is `human`. Under `plan --auto`, a new seam is sized like any other question: the stricter of its size and its matching charter line answers, and with no matching line its size alone. A new seam another region builds on is Large. With no charter, outside `--auto-grill`, no line matches, so the size alone selects the tier, and the Gated row above is the default gate list.

**Plan approvals.** Under `plan --auto`, `to-spec`'s seam check and `to-tickets`' slicing approval are asks. They are sized like any other ask and never go to the owner by default. The seam check takes the size of its seams: a new seam another region builds on is Large, an existing seam is Small. The slicing approval is Medium by rule: the panel red-teams the granularity and the blocking edges, and the tickets are published on its answer. The dependents clause counts tickets that rely on a decision's answer, not the tickets a slicing produces, so it does not fire here. With no charter they follow their sizes too: there are no pins, so the size alone answers.

- **agent:** accept the recommended answer. Record it in an ADR or the glossary for grilling and in the build report otherwise.
- **panel:** a fresh **red team** on the planner route gets the charter when there is one, the question and the recommended answer, not the planner's reasoning, and gives the strongest alternative, a concrete way the recommendation fails, and, when there is a charter, the charter criterion at risk; it reports only objections that would change the answer. The arbiter uses the charter when there is one, the question and the objections to choose the recommended answer or the red team's alternative. One red-team round per question. For a Medium decision, a panel whose arbiter upholds an objection (it chooses the red team's alternative) has no consensus, as the **debate** tier defines it, and the answer is built as `returned`. For any other size the panel's answer stands.
- **returned:** the panel answers as above. If the arbiter escalates, follow the human tier. Otherwise the plan goes on: record the answer as an ADR marked `(returned)`, file the runner-up as a `needs-info` redo ticket, and post a returned entry recommending the panel's answer and linking the ADR and redo ticket. Where the answer can sit behind one named seam (a config value, a flag, a strategy function), `to-tickets` puts it there, so the redo stays small.
- **debate:** the tier a Large decision selects. One round is two fresh red teams on the heavy-review route, each briefed as a cynic, plus the arbiter. Both get the charter when there is one, the question, the options with the recommended one marked, and the evidence, never the asker's reasoning. One is also briefed to name the option missing from the list. Each reports only objections that would change the answer. The arbiter rules each objection upheld or dismissed with a one-line reason; an objection raised by the proposer's own side is not counted, and the asker never dismisses. The debate is one more caller of the arbiter and its interface is unchanged (ADR-0003). One arbiter delegate per round rules the objections one at a time; each ruling returns one option (`upheld` or `dismissed`), a one-line reason, and high or low confidence. Consensus is a round in which no objection is upheld: the recommendation is then accepted and the plan goes on without waiting for the owner. An upheld objection revises the recommendation and starts the next round with fresh cynics, who get the revised recommendation and the upheld objections. After the third round without consensus the question follows the `human` tier, and its decision-list entry quotes the surviving objection. Cost: at most nine delegates per Large decision (three rounds of two cynics and one arbiter delegate, not counting the sizer).
- **human:** the question goes on the decision list with its recommended answer. Its branch of the design tree waits, as any unsettled prerequisite does; the rest of the frontier goes on. A Gated question's entry carries a recommendation the panel prepared: one red team and the arbiter, as for a Medium decision, except that a re-size's entry recommends the answer as built (live sizing, below).

Wherever Ask records an answer (an ADR, the glossary, the build report, a returned or human entry) it adds one line: `size: <size> (<clause>; <citation>)`. An entry that reports a hard stop, parked work or a pending gstack gate item carries no decision to size, so its line reads `size: n/a (<reason>)`. The record of a debated decision lists every dismissed objection with its reason.

**Live sizing.** A size is not fixed when a decision is recorded. Only a decision that carries a `size:` line is re-counted, and a decision the owner answered (in an attended session, by settling its `human` entry, or with ✗ on its returned entry) is never re-counted. A `(returned)` decision the owner approved with 👍, and whose `human` entry, if a re-size posted one, is not settled, is still re-counted, and the Large row's lower count for an unapproved one no longer applies to it. The lead re-counts each such decision's dependents, the tickets whose `Decisions:` line names it and the later decisions that cite it, when tickets are written, when build's **Show the order** runs, and when a new decision cites a recorded one. The count reads every ticket in the tracker that carries a `Decisions:` line, across specs, not only the spec being planned or built. The lead is the run lead in a run, and the plan or build session when there is no run lead. A subagent returns the decisions it cites in its result and does not re-count. In a run the lead re-counts when a unit returns tickets or decisions and before it delegates a build, and each build brief names the tickets that wait on a re-size, which that build does not start. A recorded decision is sized again once for each dependents count of the Large row that its dependents reach, however many re-counts follow. An entry marked `size: n/a` carries no decision and is never re-counted. A re-size runs only unattended: in an attended session a decision that reaches a count is put to the user as an attended ask, and no sizer, panel or debate runs; a count reached at build's **Show the order** is acted on once the build is unattended.

A re-size is a sizing: the lead only counts, and a fresh sizer, which is not told the earlier size, sizes the decision again from the question, the options, and the tickets and decisions that now cite it. Under `--auto-grill` outside `plan --auto`, a re-size is recorded and, as sizing there, does not change who answers; the rest of this paragraph is about every other unattended run. The options are those the record holds, and the answer as built is always one of them; the debate's missing-option cynic applies as usual. A re-size only moves a decision up a size; a result that is not larger changes nothing. A decision that moves up a size gets that size's process, the tier its new size selects with a matching charter line pinning as above, before any further ticket that names it starts. A ticket that names it waits for that process, and for the owner's answer when the process ends as a `human` entry; a ticket already running is not stopped, and the rest of the frontier goes on. Where that tier is `human` (the new size is Gated, or a charter line pins the topic to `human`), no panel or debate runs: its `human` entry recommends the answer as built and names the tickets already built on it. In a re-size's panel or debate the answer as built takes the place of the recommended answer: it is labelled as built, is not marked as the recommended option, and an objection is one that would replace it. If the panel or debate upholds no objection (consensus, in the debate's sense), the built answer stands and the new `size:` line is recorded. If it ends on an answer other than the one built (a panel whose arbiter upholds an objection, a debate that revises the answer, or a debate with no consensus after the third round), the decision follows the `human` tier: its entry recommends the outcome, quotes the upheld or surviving objection and names the tickets already built on the old answer. The rule that builds a Medium decision's answer as `returned` does not apply to a re-size. Tickets already built are not undone by the re-size itself, and nothing built is changed without the owner. A re-size that sends the decision to the owner adds a follow-up comment to its open `human` entry when it has one, with no second entry; otherwise it posts a `human` entry, which links the decision's open returned entry when there is one, and that returned entry's 👍 and ✗ keep their meaning. A re-size does not approve a decision recorded as `(returned)`: its entry stays open for the owner's 👍 or ✗. A re-size that moves a decision up is recorded where the decision is recorded, as a second `size:` line beneath the first; a posted entry takes it in a follow-up comment.

**The arbiter** is a fresh delegate on the arbiter route. Give it the question, the options with the recommended one marked, and the evidence. Withhold the asker's reasoning. It returns one option, a one-line reason, and high or low confidence. A ruling on a disputed finding, a disputed test or an objection cites its check (a command, a grep, a named source or a mutation), run by an agent other than the one that made the claim. When no check is possible the ruling says so, and the safer outcome wins: a disputed finding or objection is upheld, a disputed acceptance check counts as `red`, and a test the builder disputes stands. On such a ruling, confidence is high when the check settles the question as worded, and low when it settles a narrower question or no check was possible. Its ruling on a Large or Medium decision also lists the other decisions its answer constrains. Each listed decision is sized with that dependency counted. At every caller, the charter's `escalate` rule turns a low-confidence ruling on a hard-to-reverse decision into a human ask. With no charter, the charter template's default `escalate` line applies, so the same ruling is a human ask.

Subagents return their asks and entry details in their result. The lead posts the entries once. Run unattended gstack skills with `GSTACK_SESSION_KIND=spawned`. gstack records its auto-picks in its completion report and leaves consent, destructive or irreversible choices as pending gate items. Turn each pending item into a `human` ask, with or without a charter and whatever the charter's Autonomy lines say; it is never sized. Each auto-pick on a topic the charter puts above `agent` is re-asked, sized like any other ask; with no charter, the auto-picks stand.
Post one comment per entry on the charter's `## Parent` or, without a charter, the first issue or spec named in the command. Use `## Comments` in a local issue or spec file, adding the heading if it is missing. A session with neither prints the list at its end. Read the parent before posting, skip questions already open, and count `D<n>` up per parent. A hard-stop entry's command is the user's to run, and the lead never runs it. Nor does it run `run-guard.sh off` to get past a block; only the run's stop paths turn the guard off. A 👍 on it means the user ran it, which settles the entry.

```markdown
**D<n> · <human | returned | hard stop>** · waits: <tickets or branch, or "nothing">
<the question, one or two lines>
➡️ <recommended answer>: <one-line reason>
<!-- debated decision only: the surviving objection is quoted, then every dismissed objection is listed with its reason -->
size: <size> (<clause>; <citation>)
`<exact command>`   <!-- hard stop only -->
Reply 👍 to accept, or write your answer (✗ on a returned entry starts its redo; on a hard stop, 👍 means you ran the command).
```

## Roles

Autopilot owns dispatch because packs leave it to callers. Brief each delegate with its role and resolved route. The session that runs `run` is the **orchestrator** (start `run` on Fable at high effort). Steps without a role stay in the session that reaches them. A panel's red team and delegated design inherit **planner**, and a debate's cynic, a red team briefed as a cynic, runs on **heavy-review**. Implementation, diagnosis and mergers use **builder**, repairs use **fixer**, and weighting inherits **triage**. Use **arbiter** for rulings, **retrospective** for hardening and **small read-only tasks** for lookups. The arbiter route also serves the sizer's sizes under [Ask](#ask). T3's stage table governs delegate inheritance. Only pstack's internal roles use `~/.claude/rules/pstack-models.md`.

**TDD worker** uses its own route and shares the ticket checkout with the builder (ADR-0001 ¶2–3). For each agreed behaviour, the TDD worker writes one failing test at the ticket's seams and shows the expected failure. The builder then makes it pass and verifies green before the pair moves to the next behaviour. The builder may not edit tests the TDD worker wrote. If the builder disputes a test, record the disagreement in the builder's report for the arbiter to rule on. Only a ticket that adds no code skips the TDD worker (its diff touches no source, script, config or test file): its red-first evidence is the ticket's acceptance command failing at the base, and the build report says so.

**Review.** Dispatch a fresh independent review of each ticket candidate against its base before integration. Have the reviewer check that the builder's diff leaves the TDD worker's tests unchanged or, on a ticket that skipped the TDD worker (one that adds no code), that its diff touches no source, script, config or test file. Then dispatch one independent PR review covering integration edits before the merge gate (ADR-0001). A ticket review and a PR review each open with `Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`. A blocking finding cites a file and line and the acceptance criterion, spec decision or documented standard it breaks; anything else is a nit, recorded and never blocking. `CLEAN` means no blocking finding, `FINDINGS` one or more, and `NOT ASSESSED` that the reviewer could not read the diff or the base, or gave no status line. Choose the route anew on every review and recheck. Use **heavy-review** for Heavy work, behavioral integration edits or conflict resolutions. Otherwise use **independent code review**. Both review axes inherit that route unless individually overridden. `/security-review` follows the selected review route. Each reviewer brief carries the rule on findings about a guard or runner script from [build's Security step](#autopilot-build--unattended).

**Resolution.** At dispatch, layer `~/.config/autopilot/routes.md`, repo overrides from `docs/agents/autopilot-routes.md`, then run overrides from flags or `routes set … for this run`. Store only overrides in the repo. `--builder <model>` sets builder, fixer and their escalation route for this run. `--judge <model>` sets the arbiter, independent code review and heavy-review routes for this run. Use T3's shorthand rule there. Report flags that changed routes.

**Attempts.** Count completed failures per ticket, per PR during repairs, or per run unit. Failures include blocked implementation, tests left red, a ticket review that is not `CLEAN`, a fixer round failing proof, review or security, and blocked or infeasible units. If a ticket attempt remains after a review that is not `CLEAN`, send a fixer and count the round toward that ticket's attempts. PR fixer rounds count toward [the arbiter's five-fixer cap](#autopilot-build--unattended). Expected TDD red is progress. Retry fresh with failure evidence. A reviewer's suggested fix is not a spec decision: a fixer brief gives a reviewer's finding as evidence and never its suggested fix as permission, and before a brief allows `--force`, a delete or a kill, the lead greps the module's original spec. Attempt 2 keeps the route. Attempt 3 and later PR fixer rounds use the escalation route if set. With no escalation route, attempt 3 retries on the same route. Park tickets and units after attempt 3 fails. Quota, token or runtime limits advance to the next availability fallback within the attempt.

**Record.** Checkpoint ticket, unit or PR, role, resolved route, attempt, base SHA and, in a run, the lead's turn tally on the tracker parent before dispatch. Add candidate and verified SHAs, evidence and, in a run, the tally on return. The build report names the route that ran each attempt. T3 adds its IDs.

**Claude native.** Run the TDD worker as a fresh native subagent on its own route. Take the first Claude target in route order via Agent `model` or `claude -p --model` for PR review. On availability limits, advance to the next Claude target. Report use of the session model when the route lacks a Claude target, or the setup seed when the machine file is missing or unreadable.

## Ticket weight

Autopilot's own, because no pack skill grades a ticket's weight.

Record the weight and a one-line reason on each ready ticket.

- **Lite** is a bounded change with clear acceptance criteria.
- **Heavy** covers changes to money, auth or the data model.
- **Standard** covers all other work.

Lite and Standard run the same build, including the **Independent review**, and the same merge gate. Heavy adds `codebase-design`'s DESIGN-IT-TWICE in plan's **Architecture** and `/pstack:interrogate` in build's **Independent review**. Interrogate reports findings without fixing them.

**Simplicity wins.** pstack's "smallest change that fixes it" overrides gstack's "build the complete version".
