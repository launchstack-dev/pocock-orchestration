# /autopilot

`/autopilot` is a thin sequencer over three Claude Code skill packs:

- [gstack](https://github.com/garrytan/gstack) for product, UX, security and deploys;
- [Matt Pocock's skills](https://github.com/mattpocock/skills) for decisions, architecture, specs, test-first builds and code review;
- [pstack](https://github.com/cursor/plugins/tree/main/pstack) for proving changes in the running app and hardening against repeat mistakes.

Every step calls a skill from one of those packs. Autopilot adds only three rules of its own: the **arbiter**, the **merge gate** and filing architecture findings as issues. The full rules are in [skills/autopilot/SKILL.md](skills/autopilot/SKILL.md).

## Quick start

```text
/autopilot setup     # once per repo; installs any missing pack on first use (asks first)
/autopilot triage    # sort raw issues into ready work, with a build order
/autopilot plan      # design a feature and turn it into tickets
/autopilot build     # unattended: build, review, merge (add --prove for runtime proof)
/autopilot harden    # reflect on repeat mistakes and propose checks
/autopilot help      # which command or skill fits your situation
```

Not sure where to start? `/autopilot help "<what you're trying to do>"`.

## The flow

```text
raw issues ──► triage ──┐
                        ├─► plan ─► build ─────────────────────────────► merge
idea ─► /office-hours ──┘   decide    implement-spec (parallel by wave)    gate
                            UX         design-review (UI)                   ▲
                            arch       Prove (only with --prove)            │
                            eng        independent review ── cso ── arbiter ┘
                            spec          fail → continue (≤5) │ park │ scrap → plan
                            tickets
```

Outside the flow: `/qa-only` and `/qa` test the running app by hand, and `/pstack:arena` weighs competing designs.

## Commands

| Command | Attended? | What it does |
|---|---|---|
| `help [question]` | yes | Names the command or pack skill that fits, like Pocock's `ask-matt`. |
| `setup [repo]` | yes, once per repo | Installs missing required packs once per machine, after one approval. It offers pstack as optional and configures its model roles when installed. Then it runs `setup-matt-pocock-skills`, writes autopilot's `## Skill routing` block, and opens a draft PR. When setup is given `--prove`, it runs `/autopilot verify` on the setup branch before opening the PR. |
| `architecture [direction]` | yes | Pocock `improve-codebase-architecture` explores the code and writes its HTML report. Then the findings are filed: one parent issue plus one `needs-triage` sub-issue per candidate, with `Blocked by:` order and diagrams, for `triage` to pick up later. |
| `triage [repo]` | yes | Pocock `triage` labels each issue. The `ready-for-agent` ones get grouped: a standalone issue builds alone, related issues go through `to-spec` and `to-tickets` so they get a build order, and big ones go to `plan`. `build` never takes raw issues. |
| `plan [repo]` | yes (or `--auto-grill`) | `grill-with-docs` → UX (`/plan-design-review`, `/design-consultation`, `/design-shotgun` or `prototype`) → `codebase-design` + pstack red flags → `/plan-eng-review` → `to-spec` → `to-tickets`. |
| `build [repo]` | no | Setup check → call `/autopilot verify` first when build is given `--prove` (needs pstack) → ticket-graph check → `implement-spec` → `/design-review` (UI) → Prove (**off by default**; `--prove` adds `verify-<app>` + `blast-radius`) → independent `claude -p` review → `/cso` when risky → arbiter → merge gate → report. |
| `verify [repo]` | yes | Creates the repo's verify skill if it is missing and refreshes it if stale. When called directly, it refreshes existing skills regardless of age. `build` calls it with `--prove`. |
| `harden` | yes | Runs `reflect` and `correct` to propose types, lint rules, or tests for repeat mistakes. |

Options for the commands above

- `--auto-grill` (plan): the agent drafts the decision answers and the arbiter signs them off. Any new architecture seam still comes to you.
- `--auto` (plan): run planning unattended against the charter. Requires `docs/agents/charter.md`.
- `--prove`: turn on Prove (the verify-skill check, `verify-<app>` and `blast-radius`). It is off by default because it costs a lot of tokens.
- `--builder sonnet|opus`: the model for implementers and fixers. Sonnet is the default, and it escalates to Opus on the third attempt at the same ticket or PR.
- `--judge sonnet|opus`: the model for the arbiter, `/cso` and both code reviews. Opus is the default.

`/office-hours`, `/autoplan` and `/pstack:arena` stay human-only. Autopilot never calls them. Use `arena` occasionally, when one attempt at a design would lock in the wrong shape: it fans out N candidates, picks a base and grafts in the best parts of the rest, so it costs several runs.

## The rules autopilot adds

- **Arbiter.** After a failed proof, review or security check, a fresh agent decides one of:
  - continue with another fixer;
  - park the PR for you;
  - scrap back to design.

  A PR gets at most 5 fixer runs.
- **Merge gate.** A PR merges only when all of these hold:
  - Prove passed, if `--prove` was used;
  - an independent review in a separate session is clean;
  - `/cso` is clean, when it ran;
  - local CI is green.

  Hard stops never merge unattended: migrations, customer email, production config, secrets, anything irreversible. Deploys stay with you.

## Models

Start `build` from a Sonnet session. Implementers, mergers and fixers run on Sonnet and move to Opus on the third attempt at the same ticket or PR; the arbiter, `/cso`, and both code reviews run on Opus. `plan` and `/design-review` use whatever the session runs. The table is in [SKILL.md](skills/autopilot/SKILL.md).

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
git clone https://github.com/launchstack-dev/pocock-orchestration.git ~/Projects/pocock-orchestration
ln -s ~/Projects/pocock-orchestration/skills/autopilot ~/.claude/skills/autopilot
ln -s ~/Projects/pocock-orchestration/skills/flows ~/.claude/skills/flows
```

For Codex, link both skill directories under `~/.agents/skills/` using the same commands with that destination. Open a fresh T3 Codex session in the target repository and invoke `$autopilot setup`. Machine-wide model choices carry into each project. Use `$autopilot routes` to see effective roles, then ask for a change such as `$autopilot routes set triage to Sonnet for this repo`. Ticket weighting inherits triage until overridden. See the [T3 execution guide](skills/autopilot/T3.md).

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
| pstack reviewers all run on one model | Claude Code can't run Grok. `setup-pstack` maps those roles to Opus or Sonnet. |

## Layout

```text
skills/autopilot/SKILL.md   the skill (the only file Claude reads)
tests/test_skills.py        checks every routed skill is installed and key rules hold
```
