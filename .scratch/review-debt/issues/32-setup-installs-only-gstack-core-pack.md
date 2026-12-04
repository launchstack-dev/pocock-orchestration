# 32: setup's gstack install line no longer installs the skills autopilot uses

Status: needs-triage
Blocked by: None
Source: the gstack upgrade to 1.107.0.0 on 2026-12-04 (D3 in `.scratch/security-review/spec.md`).

Facts, checked on 2026-12-04:

- Since gstack 1.104, a bare `./setup` installs only the Core pack (10 skills). After the upgrade, eight skills autopilot names were gone from `~/.claude/skills`: `plan-design-review`, `design-consultation`, `design-shotgun`, `design-review`, `land-and-deploy`, `canary`, `qa-only` and `build-check`. The suite went `8 failed, 463 passed`.
- Fixed on this machine with `./setup --add-include plan-design-review,design-consultation,design-shotgun,design-review,land-and-deploy,canary,qa-only,build-check` (saved as `skill_includes`, so later upgrades keep them). The suite is back to `471 passed`. Only the Claude host got the includes.
- Setup's **Packs** step in `skills/autopilot/SKILL.md` still says `git clone --single-branch --depth 1 … && ./setup`. On a new machine that leaves those eight skills missing.
- The `--depth 1` clone also made `/gstack-upgrade` refuse the fast-forward ("local commits or a diverged history") until `git fetch --unshallow origin` was run.

➡️ Recommended: `bug`, `ready-for-agent`, Lite. Setup's **Packs** step adds the `--add-include` list to the gstack install line, drops `--depth 1`, and the README's upgrade line says to run `git fetch --unshallow origin` once on an older shallow install. One `tests/test_skills.py` test: every gstack skill in the suite's installed list outside the Core pack appears in the include list. Decide whether Codex needs the same includes.

## Comments
