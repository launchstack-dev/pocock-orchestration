# /autopilot

A thin sequencer over three skill packs. `/office-hours` and `/autoplan` stay human-only. Each phase calls one pack skill.
The full rules are in [skills/autopilot/SKILL.md](skills/autopilot/SKILL.md).

| Command | Attended? | Phases |
|---|---|---|
| `/autopilot setup [repo]` | yes, once per repo | `setup-matt-pocock-skills` → autopilot's `## Skill routing` block (replaces gstack's) → `verify-<app>` via `/pstack:create-verification-skill` → draft PR |
| `/autopilot plan [repo]` | yes (or `--auto-grill`) | `grill-with-docs` → UX (`/plan-design-review`, `/design-consultation`, `/design-shotgun` or `prototype`) → `codebase-design` + pstack red flags → `/plan-eng-review` → `to-spec` → `to-tickets` |
| `/autopilot build [repo]` | no | `implement-spec` → `/design-review` (UI) → `verify-<app>` + `/pstack:blast-radius` → independent `claude -p` review → `/cso` when risky → merge gate; report via `/pstack:ketchup` |
| `/autopilot harden` | yes | `/pstack:maintain-verification-skill` → `/pstack:reflect` → `/pstack:correct` |

Autopilot adds only two rules of its own:

- **Arbiter:** after a failed check, a fresh agent chooses continue, park or
  scrap, with at most 5 fixer runs.
- **Merge gate:** merge only when Prove passed, an independent review is clean,
  `/cso` is clean (when it ran) and local CI is green. Hard stops, such as
  migrations, customer email, prod config and secrets, never merge unattended.
  Deploys stay with you.

## Install

- **Pocock:** `npx skills@latest update -g`, plus
  `npx skills add mattpocock/skills -g -s implement-spec`.
- **pstack:** `/plugin marketplace add cursor/plugins`, then
  `/plugin install pstack@cursor-plugins`. Map its Grok seats to `opus` or
  `sonnet` in `~/.claude/rules/pstack-models.md`.
- **gstack:** keep `update_check` and `auto_upgrade` off, and upgrade by hand.
- **Per app:** nothing. The first `build` in a repo without a `verify-<app>`
  skill creates one with `/pstack:create-verification-skill`.

After any upgrade, run `python3 -m pytest -q`.
