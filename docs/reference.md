# Reference

Every command, option and file autopilot reads or writes. The full rules are in [`skills/autopilot/SKILL.md`](../skills/autopilot/SKILL.md). See [how it works](how-it-works.md) for the diagrams.

In Claude Code the command is `/autopilot <command>`. In Codex it is `$autopilot <command>`.

## Commands

| Command | Mode | What it does |
|---|---|---|
| `help [question]` | attended | Names the command or pack skill that fits your situation. With no question, it prints the situation table. |
| `setup [repo]` | attended, once per repo | Installs any missing packs after one approval, then registers the run guard. Runs `setup-matt-pocock-skills`, writes the `## Skill routing` block, and opens a draft PR. |
| `routes [show \| set \| reset]` | attended | Shows or changes which harness and model runs each role. See [Routes](#routes). |
| `architecture [direction]` | attended | Runs Pocock `improve-codebase-architecture` and files its findings as `needs-triage` issues. |
| `triage [repo]` | attended | Runs Pocock `triage`, then groups the `ready-for-agent` issues by dependency (shared files or an order make one spec with edges; separate groups are independent) and shows each group's waves before you approve. |
| `charter` | attended | Writes `docs/agents/charter.md` and `docs/agents/acceptance.json`, dry-runs the checks, creates the parent issue, and opens the PR you merge. |
| `plan [repo]` | attended by default | flows → `grill-with-docs` → UX → `codebase-design` → `/plan-eng-review` → `to-spec` → `to-tickets`. |
| `build [repo]` | unattended | Builds ready tickets, reviews them, and merges through the merge gate. |
| `verify [repo]` | attended | Creates or refreshes the repo's `verify-<app>` skill. It is used only with `--prove`. Needs pstack. |
| `harden` | attended | Runs `/pstack:reflect`, then `/pstack:correct`, which turns repeat mistakes into types, lint rules or tests, then the decision review. Needs pstack. |
| `launch [repo]` | attended, short | Preflight → Brief → Confirm → Start → Owner's thread. It starts an unattended `run`, running `charter` first when there is no charter. |
| `run` | unattended | The long loop that `launch` starts: plan and build from the charter until `bin/acceptance` says DONE (with no charter, until every named spec is merged) or the turn bound, with at most one extension it grants itself, is reached. You don't type it yourself. |

The `flows` skill (`skills/flows/`) is also available on its own: it maps the user flows a feature serves before planning.

## Options

| Option | Applies to | Effect |
|---|---|---|
| `--auto-grill` | `plan` | The agent drafts each grilling answer, and the arbiter approves it against the charter or sends it to you. A new architecture seam always goes to you. |
| `--auto` | `plan` | Plans unattended against the charter. It needs `docs/agents/charter.md`. |
| `--prove` | `setup`, `build` | Turns on Prove: the verify-skill check, `verify-<app>` against the running app, and `/pstack:blast-radius`. It is off by default because it is token-heavy, and it needs pstack. |
| `--builder <model>` | `build`, `run` | A run override for the builder, the fixer and their escalation route. |
| `--judge <model>` | `build`, `run` | A run override for the arbiter, the independent code review and the heavy-review routes. |
| `[repo]` | most commands | The target repo, when it isn't the current directory. |

### Plain-language extras for `launch`

`launch` also accepts these in plain words:

- **A turn bound**, for example "for 200 turns". The default is 100. Launch can recommend one: about 10 turns per ticket per review round, plus 5 per long gate, with a minimum of 40. At the bound a run that is still making progress extends itself once; a second extension is yours.
- **Named specs**, for example "build specs X and Y". These are needed when the charter isn't merged yet.
- **Run notes**, for example "skip the mobile layout". They are posted as one comment on the parent and apply to this run only.

## Routes

A route is the harness, model and options for one role. Routes are resolved in layers, and each later layer overrides the earlier one:

1. the machine defaults in `~/.config/autopilot/routes.md`, which setup seeds;
2. the repo overrides in `docs/agents/autopilot-routes.md`;
3. the run overrides, from `--builder`, `--judge` or `routes set … for this run`.

```text
/autopilot routes                              # show the effective routes and where each comes from
/autopilot routes set builder to sonnet for this repo
/autopilot routes set triage to codex gpt-6.2-sol globally
/autopilot routes reset builder for this repo
"use Opus for the arbiter for this run"         # plain language works too
```

The roles are:
- orchestrator, which is the session that runs `run`;
- planner, heavy-review and arbiter;
- independent code review;
- builder and fixer;
- TDD worker;
- triage;
- retrospective;
- small read-only tasks.

Attempt 2 of a ticket keeps its route. Attempt 3 and later fixer rounds escalate to the role's escalation route.

## Files in the target repo

| File | Written by | Purpose |
|---|---|---|
| `CLAUDE.md` or `AGENTS.md`, `## Agent skills` | `setup` (Pocock) | Issue tracker, triage labels, domain docs. |
| `CLAUDE.md`, `## Skill routing` | `setup` | One owner per job. Its `<!-- autopilot` marker keeps gstack from adding its own routing block. |
| `docs/agents/charter.md` | `charter` | What the run decides against: destination, features, success measures, principles, constraints, autonomy tiers, parent issue. |
| `docs/agents/acceptance.json` | `charter` | The done checks. See below. Any PR that changes it waits for you. |
| `docs/agents/autopilot-routes.md` | `routes set … for this repo` | Repo route overrides only. |
| `docs/flows.md` | `flows` | Actors, jobs, flows, and the features hung on each step. |
| `GLOSSARY.md`, `docs/adr/` | `grill-with-docs` | Decisions and terms. |
| `.claude/skills/verify-<app>/` | `verify` | The pstack verification skill, used only with `--prove`. |

### `acceptance.json`

```json
{
  "setup": "bun install --frozen-lockfile",
  "checks": [
    {"id": "signup-flow", "measure": "a new user can sign up", "check": "bun test e2e/signup", "timeout": 600},
    {"id": "looks-right", "measure": "owner approves the landing page", "check": "owner"}
  ]
}
```

- `setup` is optional. It runs once in a fresh checkout and uses a frozen install.
- Each check has an `id` (unique, no spaces), a `measure` (the charter's success measure) and a `check` (a shell command, or `owner` for one you confirm yourself).
- `timeout` is in seconds. The default is 600 and the maximum is 86400.
- At least one check must be a command. No command may edit tracked files.

## Tools in `skills/autopilot/bin/`

### `acceptance <ref>`

```bash
git fetch origin main
~/.claude/skills/autopilot/bin/acceptance refs/remotes/origin/main
```

It runs every check in a fresh worktree of `<ref>` and prints a table. The last line of stdout is the verdict.

| Exit | Meaning |
|---|---|
| 0 | `verdict: DONE`: every command check passed. |
| 1 | `verdict: NOT DONE`: it names the red ids. |
| 2 | The list is missing or invalid, the worktree could not be made, setup failed, or the run was interrupted. The verdict line says which. There is no result for the checks. |

### `run-guard.sh`

This is a PreToolUse hook that is active only while a run is on in that repo.

```bash
run-guard.sh status [claude] [codex]   # is the hook registered for each harness? is a run active?
run-guard.sh on <run id>               # arm it (the run's first turn does this)
run-guard.sh off <run id>              # disarm it (the run's stop does this)
```

`status` prints the categories it blocks; the script is the only list. A blocked command prints the exact `off` command that clears it, or an `rm -r` of the marker when the guard can't read it. Only you run that command. The run never turns its own guard off to get past a block.

## Labels and weights

- **Triage roles**, from `docs/agents/triage-labels.md`: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`.
- **Ticket weight** is recorded on each ready ticket:
  - **Lite** is a bounded change with clear criteria.
  - **Standard** is everything else.
  - **Heavy** covers money, auth or the data model. It adds DESIGN-IT-TWICE in planning, `/pstack:interrogate` in review, and always runs `/security-review`.
- **Decisions** line: each ticket names the ADRs and decision-list entries it depends on, so a decision's dependents can be counted ([Ask](../skills/autopilot/SKILL.md#ask), live sizing).

## Never called by autopilot

`/office-hours`, `/autoplan` and `/pstack:arena` are yours to run. Autopilot doesn't use `/review`, `/investigate`, `/spec` or `/build-check` either, because each of those jobs has another owner in the routing block.
