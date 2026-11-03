# /autopilot

A thin sequencer over three skill packs. Each phase calls one pack skill.
The full rules are in [skills/autopilot/SKILL.md](skills/autopilot/SKILL.md).

| Command | Attended? | Phases |
|---|---|---|
| `/autopilot plan [repo]` | yes, one context | gstack `/office-hours` (→ `/plan-eng-review`), Pocock `grill-with-docs`, `codebase-design` + pstack red flags, Pocock `to-spec` → `to-tickets` |
| `/autopilot build [repo]` | no | Pocock `implement-spec` (tdd, code-review, PR) → `verify-<app>` + `/pstack:blast-radius` → independent `claude -p` review → gstack `/cso` when risky → merge gate |
| `/autopilot harden` | yes | `/pstack:reflect` → `/pstack:correct` |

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
- **Per app:** `/pstack:create-verification-skill` once, to create its
  `verify-<app>` skill.

After any upgrade, run `python3 -m pytest -q`.
