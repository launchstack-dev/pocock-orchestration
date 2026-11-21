---
name: autopilot
description: Sequences gstack, Matt Pocock and pstack skills through plan → build → harden. Plan is mostly attended; build runs unattended to a merged PR when proof and an independent review pass.
argument-hint: "help | setup | architecture | triage | plan | build | verify | harden  [repo]  [--auto-grill]  [--prove]  [--builder sonnet|opus]  [--judge sonnet|opus]  [--effort lite|standard|heavy]"
disable-model-invocation: true
---

# Autopilot

A thin sequencer. Each step calls one skill from a pack. Every rule here belongs to a pack except three, which are autopilot's own: the **arbiter**, the **merge gate** and filing architecture findings (`/autopilot architecture`).

**Calling skills.** gstack skills run through the Skill tool. Pocock and pstack skills are user-only (`disable-model-invocation`), so read their `SKILL.md` and follow it. That is Pocock's `chief-of-staff` pattern, and it is what pstack's Claude Code adapter prescribes.

```bash
skill() { for d in ~/.claude/skills ~/.agents/skills ~/.claude/plugins/cache/*/pstack/*/skills; do [ -f "$d/$1/SKILL.md" ] && echo "$d/$1/SKILL.md" && return; done; echo "missing: $1" >&2; return 1; }
```

**Human only, never called by autopilot:** `/office-hours`, `/autoplan` and `/pstack:arena`.

## `/autopilot help [question]` — which command or skill fits

This is the stack's `ask-matt`. Read the user's situation, then name the one subcommand or pack skill that fits, and what comes after it. Before you recommend a pack skill, read its `SKILL.md`. Without a question, print this table.

| Situation | Run |
|---|---|
| First time in this repo, or on this machine | `/autopilot setup` |
| An idea, and you're not sure what to build | `/office-hours` (you run it), then `/autopilot plan` |
| Bugs, requests or issues piling up in the tracker | `/autopilot triage` |
| A feature to design and turn into tickets | `/autopilot plan` |
| Tickets are ready | `/autopilot build` |
| The app changed and the proof map may be out of date | `/autopilot verify` |
| After a few builds, or the same mistakes keep coming back | `/autopilot harden` |
| A bug | Pocock `diagnosing-bugs` |
| Review a branch or PR by hand | Pocock `code-review` |
| Open a PR from a branch you built by hand ("ship it") | `/ship` |
| Merge and deploy to production ("deploy", "land", "go live") | `/land-and-deploy`, then `/canary` |
| One attempt at a design, interface or spec would lock in the wrong shape (occasional, token-heavy) | `/pstack:arena`, run by you |
| Test the running app for bugs | gstack `/qa-only` (report only, feed the findings to `/autopilot triage`) or `/qa` (finds and fixes) |
| Codebase upkeep, not a feature | `/autopilot architecture`, then `/autopilot triage` |
| Which skill owns a job | the `## Skill routing` block in the repo's CLAUDE.md |

## `/autopilot setup` — attended, once per repo

Each pack writes its own config into a repo. gstack's write collides with autopilot, because it offers its own `## Skill routing` block, which routes to `/review`, `/investigate`, `/spec` and `/autoplan`. Setup configures every pack in one pass, with one owner per job.

0. **Packs, once per machine.** Check that the packs resolve, using `skill`: gstack `office-hours`, Pocock `grill-with-docs` and `implement-spec`, and pstack `blast-radius`.
   - **If any are missing,** list them and ask once with AskUserQuestion before installing (recommend yes). gstack's `./setup` needs Bun 1.3.3 or newer and registers hooks in `settings.json`, and pstack adds about 4.8k tokens to every session. On yes, install the missing ones yourself:
     - **gstack:** `git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack && cd ~/.claude/skills/gstack && ./setup`, then `gstack-config set update_check false` and `gstack-config set auto_upgrade false`.
     - **Pocock:** `npx skills@latest add mattpocock/skills -g -y`, plus `-s implement-spec`.
     - **pstack:** `claude plugin marketplace add cursor/plugins && claude plugin install pstack@cursor-plugins`.
   - **If `~/.claude/rules/pstack-models.md` is missing,** follow `setup-pstack`'s steps 1–6, which choose a model and budget per role. Recommend the `medium — high reasoning` budget. The default, `large`, runs every pstack judge at xhigh, which makes Prove's `blast-radius` slow and costly for little gain. Skip its step 7 (step 3 below builds the verify skill) and its step 8 (formal verification is not part of this flow).
   - Re-check with `skill` before going on.
1. **Pocock.** Follow `setup-matt-pocock-skills`; the user answers its questions. It writes the `## Agent skills` block and `docs/agents/*`, and creates the tracker labels.
   - **Glossary name.** Pocock now calls the glossary `GLOSSARY.md`, not `CONTEXT.md`. When setup offers to `git mv` a legacy `CONTEXT.md` (or `CONTEXT-MAP.md`) to its `GLOSSARY` name, answer yes. A repo with both names makes skills disagree about which one to read.
2. **Routing.** Write the block below into the same `CLAUDE.md` or `AGENTS.md`.
   - gstack offers its own routing block only when no `## Skill routing` heading exists. With this one in place it never offers, and no global setting changes.
   - If gstack's block is already there, replace it, and show the user the diff first.
3. **Verify skill** (only with `--prove`; Prove is off by default). Unless a `verify-*` skill exists under `.claude/skills/` or `.cursor/skills/`, build one with `/pstack:create-verification-skill`.
4. **Commit and push.** Commit it all as `chore: autopilot setup` on a branch, and push it as a draft PR.

```markdown
## Skill routing
<!-- autopilot: one owner per job; run /autopilot setup to regenerate -->
Use only the owner listed for a job:
- Decisions, glossary, ADRs → grill-with-docs
- UX plan review → /plan-design-review · design system → /design-consultation · visual options → /design-shotgun or prototype
- Architecture → codebase-design, then /plan-eng-review
- Incoming issues and bug reports → triage
- Spec and tickets → to-spec, then to-tickets
- Build → implement-spec (implement for one ticket), with tdd
- Code review → code-review · bugs → diagnosing-bugs · visual polish → /design-review
- Testing the running app → /qa-only (report) or /qa (find and fix); not part of /autopilot build
- Proof → the repo's verify-* skill and /pstack:blast-radius · security → /cso
- Ship (open or update a PR from a branch) → /ship. It bumps VERSION and CHANGELOG, opens the PR, and never merges.
- Deploy (merge and release to production) → /land-and-deploy, which runs the repo's deploy script, then /canary
- Inside /autopilot build, PRs come from implement-spec and merge through the merge gate. /ship is not called there.
- Human only: /office-hours, /autoplan, /pstack:arena
- Not used here: /review, /investigate, /spec, /verify
```

## `/autopilot architecture [direction]` — attended

Runs an architecture review and saves its findings to the tracker, so they can be triaged and worked through one at a time later. The filing step is autopilot's own: Pocock `improve-codebase-architecture` goes straight from its report to grilling, and nothing keeps the other candidates once the session ends.

1. **Review.** Follow Pocock `improve-codebase-architecture`, steps 1 and 2 only: explore, then write and open the HTML report. A `direction` argument goes to its step 1. Verify the top candidate's main claim in the code yourself; the explorer is a fresh reader, not a judge.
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
3. **Stop.** Print the parent issue link and the sub-issue list. Don't grill here. When `/autopilot triage` routes a candidate to `/autopilot plan`, plan step 1 runs `improve-codebase-architecture` step 3 (its grilling loop) on that issue. A rejected candidate is closed with its reason, plus an ADR when a future review would otherwise suggest it again.

## `/autopilot triage` — attended

Turns raw issues (bug reports, requests, an old backlog) into work `build` can take. `build` never takes raw issues, because they carry no `Blocked by:` order.

1. **Label.** Follow Pocock `triage`, starting with "show me anything that needs my attention". You pick each issue and approve its outcome. Every issue ends with one category (`bug` or `enhancement`) and one state:
   - `ready-for-agent`: it has an agent brief, so `build` can take it;
   - `ready-for-human`, `needs-info`, `wontfix`: `build` never touches these.
2. **Group the `ready-for-agent` issues.** Show them grouped and recommend one route per group; you approve the grouping:
   - **Stands alone** (no other open issue touches the same code or needs it first): `/autopilot build #<n>`. One issue is a one-ticket graph, so there is nothing to order.
   - **Related** (same area, or one needs another done first): run `to-spec` on the group, then `to-tickets`, which writes the `Blocked by:` edges. Then `/autopilot build <spec>`.
   - **Too big for one PR**: send it to `/autopilot plan`.
3. **End** with the list of build commands to run, in order.

## `/autopilot plan`

Run it in one context. Don't compact before `to-tickets`, because `to-spec` builds the spec from this conversation.

1. **Decide.** Run Pocock `grill-with-docs`, which writes `GLOSSARY.md` and ADRs. If you ran `/office-hours` first, start from its design doc.
   - **Attended** (the default): you answer each question.
   - **`--auto-grill`**: the agent drafts each question's recommended answer, and the **arbiter** reviews the drafts. Any decision the arbiter won't approve goes on your decision list. Reusing an existing seam can be approved this way. A **new** seam always goes to you.
2. **UX** (UI features only):
   - Run gstack `/plan-design-review` with you there. It covers information architecture, the empty, error and loading states, user journeys and responsive layout.
   - For a new app, run `/design-consultation` once to produce `DESIGN.md`.
   - For a new screen, use `/design-shotgun`. For a screen in an existing app, use Pocock `prototype` in UI mode. You pick the result.
3. **Architecture.** Use Pocock `codebase-design` as the bench, with pstack's design red flags as the checklist (`architect/references/design-red-flags.md`). Heavy tickets also get `codebase-design`'s DESIGN-IT-TWICE. Never run `/architect`: its implement phase writes code with no checkpoint.
4. **Eng review.** Run gstack `/plan-eng-review` last, so it reviews every amendment made before it.
5. **Spec and slice.** Run Pocock `to-spec`, then `to-tickets`.
   - The spec links the approved mockup as the UI contract.
   - The seams agreed here are the ones `tdd` builds against.
   - Tag each ticket Lite, Standard or Heavy. Heavy means money, auth or the data model.

## `/autopilot build` — unattended

Set `GSTACK_SESSION_KIND=spawned`. Keep a decision trail with `/pstack:show-me-your-work`.

**First, before any other work: the setup check.** Look in `CLAUDE.md` or `AGENTS.md` for both:
- an `## Agent skills` block;
- an `## Skill routing` block carrying the `<!-- autopilot` marker;
- no legacy `CONTEXT.md` still in place of `GLOSSARY.md`.

If either is missing, ask once with AskUserQuestion before any work: "**`<repo>` isn't set up for autopilot. Run setup now, then continue the build?**" Recommend yes. On yes, run every **`/autopilot setup`** step yourself, then go on with this build. On no, stop.

**Then the verify-skill check — only with `--prove`.** Prove is off by default, so without the flag skip this check and the stale check below; build never creates or refreshes `verify-<app>`. Building the verify skill starts and stops the app's dev processes, so it happens here, before any build work is running. It must never happen part-way through a run.
1. Look for a `verify-*` skill under the repo's `.claude/skills/` or `.cursor/skills/`. A skill pstack made under Cursor counts.
2. If there is none:
   - Make this the first thing the user sees: "**`<repo>` has no verification skill. Building `verify-<app>` now with `/pstack:create-verification-skill` (local dev only), before the build starts.**"
   - Also send it as a push notification when the session can.
3. Build it against the base branch with `/pstack:create-verification-skill`. That skill proves itself end to end once and cleans up only what it started.
4. Create the integration branch now, and commit the skill there as its first commit, so the independent review sees it. `implement-spec` then uses that branch instead of creating its own.
5. If it cannot be built (no dev environment, a missing secret), stop the run before any build work, and tell the user what is missing.

If the skill exists, check whether it is stale. Find the last commit that touched it (`git log -1 --format='%h %cr' -- '<skill dir>'`), then count the commits since (`git rev-list --count <that>..HEAD`).
- **Stale** means 3 or more days old, or 10 or more commits behind. When it is stale, ask the user once, before the build goes unattended. Recommend the refresh, because a stale map proves against screens that may have changed:
  - **Refresh first.** Run `/pstack:maintain-verification-skill` now. Instead of its own PR, its corrections go in as the first commit of the integration branch.
  - **Build with the current map.**
- If there is no answer, build with the current map and note it in the report.

**Then the ticket-graph check.** `implement-spec` runs every ticket on its frontier at once. A ticket with no blocking edges is on the frontier, so a backlog without edges gets built all in parallel, in no order.
1. **Find the work.** `build` takes exactly one of:
   - a spec and its tickets, from `/autopilot plan` or `/autopilot triage`;
   - one `ready-for-agent` issue, `#<n>`. It runs as a one-ticket graph.

   Anything else (several raw issues, a label query, "the backlog") is untriaged. Never build it. Ask once with AskUserQuestion: "**These issues aren't triaged, so they have no build order. Run `/autopilot triage` on them now?**" Recommend yes. On yes, run triage with the user, then build what it routes to `build`. On no, stop.
2. **Check the edges.** Every ticket must declare its blockers: a `Blocked by:` line locally, or native blocking links on GitHub. `to-tickets` always writes one, and "None — can start immediately" counts.
3. **Show the order** before any work. Print the graph as waves: wave 1 is the tickets with no blockers, wave 2 is those unblocked by wave 1, and so on. Put it in the report.
   - **Collisions.** `implement-spec` orders tickets only by `Blocked by:`, so two tickets in one wave can still edit the same files. If two tickets in a wave name the same file or module, move the later one to the next wave and say why in the printout.
4. **If edges are missing or form a cycle,** ask once with AskUserQuestion. Recommend the first option, since order is a planning decision:
   - **Re-slice first:** run `to-tickets` on the spec, so every ticket gets its edges, then continue.
   - **Build them as independent:** only if the user is sure no ticket depends on another.

6. **Build.** Run Pocock `implement-spec`: each ticket goes through `tdd` in its own worktree, lands on one integration branch, gets `code-review` and one fixer pass, and ends up in a PR.
7. **Design review** (UI tickets only). Run gstack `/design-review` in the gstack browser. Its fixes are committed, so it runs before Prove and before the independent review.
8. **Prove.** OFF by default (owner, 2026-11-04: too many tokens). Run it only when the user passes `--prove` or asks for it; otherwise say "Prove off" in the build report and go on to step 9. When it runs, both halves run:
   - **Runtime proof.** Run the repo's `verify-<app>` against the running app, checking it against the approved mockup.
     - Never refresh it here. The feature map is updated in `harden`.
     - Local dev only, never against production.
   - **Blast radius.** Run `/pstack:blast-radius` on the diff, every time. It needs no verify skill.
   - **Cannot run it?** Report that as a Prove miss. The arbiter decides what happens next, and nothing merges.
   - Never use gstack `/verify` here; it edits code.
9. **Independent review.** Start a **separate session**, fresh with `claude -p` and carrying no context from this run.
   - It runs Pocock `code-review` on the PR against its base and posts the result with `gh pr review`.
   - For Heavy tickets it also runs `/pstack:interrogate`, which reports and never fixes.
10. **Security.** Run gstack `/cso --diff` when the diff touches auth, payments, email or secrets. Its findings go to the user and are never fixed automatically.

**The arbiter** (autopilot's own). After any failed Prove, review or security check, a fresh agent gets the spec, the tickets and every round's findings, then chooses one of:
- **continue**: run one fresh fixer, then steps 7–10 again;
- **park**: the PR waits for the user, along with the findings;
- **scrap**: go back to plan step 3. This is `/architect`'s scrap rule: two departures of the same kind, or casts needed to compile.

There are at most **5** fixer runs per PR; the next failure parks it.

**The merge gate** (autopilot's own). Merge only when every one of these holds on the PR's current head:
- Prove passed, when it ran (it is off unless `--prove`);
- the independent review is clean;
- `/cso` is clean, if it ran;
- the repo's CI entry point is green locally.

Then run `gh pr merge <n> --squash --match-head-commit <sha>`. Deploys stay with the user: `/land-and-deploy`, then `/canary`.

**Hard stops.** These wait for the user and never merge unattended:
- database migrations;
- anything that emails real customers;
- production config;
- secrets;
- any irreversible action.

**Report** with `/pstack:ketchup`:
- PRs merged;
- PRs parked, with the arbiter's reason;
- verify skills built this run, and proofs that could not run;
- decisions waiting on the user;
- hard stops hit.

## `/autopilot verify` — attended

Run the verify-skill work on its own, between builds. If there is no `verify-*` skill under `.claude/skills/` or `.cursor/skills/`, build one with `/pstack:create-verification-skill`. Otherwise refresh it with `/pstack:maintain-verification-skill`. Either way, commit the result on a branch and push it as a draft PR.

## `/autopilot harden` — attended

11. If the repo has a `verify-*` skill, run `/pstack:maintain-verification-skill` first (skip it otherwise; it drives every feature live and is token-heavy). It drives every feature in the map and ends as clean, changed (one PR of corrections to the skill only) or blocked, so the next build proves against a map that still matches the app. A product regression it finds is reported to the user and never patched in the skill.
12. Run `/pstack:reflect`, which waits for your approval. Then run `/pstack:correct`, which turns repeated mistakes into types, lint or tests. Any workflow change goes through the `github-actions-budget` skill.

## Models

Whoever spawns a subagent sets its model; passing `model` on the Agent call (and `--model` on `claude -p`) overrides the session's. Run `build` from a Sonnet session. Autopilot's choices (the owner's, 2026-11-07):

| Work | Model |
|---|---|
| `implement-spec` exploration, implementers and mergers; every fixer | `sonnet` |
| `code-review` inside `implement-spec`, and the independent review (`claude -p --model opus`) | `opus` |
| The arbiter | `opus` |
| `/cso` (run it in an Opus subagent) | `opus` |
| `/design-review`, and all of `plan` | the session's model (`plan`: start it on Opus) |
| pstack roles (`interrogate`, `blast-radius`) | `~/.claude/rules/pstack-models.md` |

**Escalation.** Builders start on Sonnet and move up when the same work keeps failing. Count attempts per ticket (implementers) and per PR (fixers): attempts 1 and 2 run on Sonnet, attempt 3 and later run on Opus. A failed attempt is an implementer that reports blocked or leaves tests red, or a fixer round whose proof, review or security check still fails. Each retry is a fresh agent that gets the previous attempt's failure notes. The arbiter's 5-fixer cap still applies, and its report names the model that ran each attempt.

**Overrides.**
- `--builder opus` runs implementers, mergers and fixers on Opus from attempt 1, with no escalation. `--builder sonnet` is the default.
- `--judge sonnet` runs the arbiter, `/cso` and both code reviews on Sonnet to save tokens. `--judge opus` is the default.
- Say so in the build report when either flag changes the table above.

The two reviews are the knob if cost bites: the independent one gates the merge, so keep it on Opus; the one inside `implement-spec` could drop to Sonnet.

## Effort

| Level | Runs |
|---|---|
| Lite | 5 → 6 → merge gate (add 8 with `--prove`) |
| Standard | everything for the ticket's scope |
| Heavy | everything, plus DESIGN-IT-TWICE and `/pstack:interrogate` |

**Simplicity wins.** pstack's "smallest change that fixes it" overrides gstack's "build the complete version".
