# 01: `/autopilot audit [scope]` on one model (tracer bullet)

**What to build:** the owner runs `/autopilot audit [scope]` in any git repo, set up for
autopilot or not, and gets a ponytail report in the chat. With no scope or an existing
path it runs `ponytail-audit`; with a ref, a range, a PR or `uncommitted` it runs
`ponytail-review` of that change. The first line names the skill, the scope, the base and
head SHAs and the model. The audit runs on the new `audit` stage route, which inherits
`heavy-review`. It runs in this session when the route matches the session's model, and
in one fresh delegate otherwise (T3 `delegate_task`, `role: review`, `isolation: shared`;
Claude native: one Agent subagent). It changes no files. If HEAD or the working tree
changed during the run, the report says so. If ponytail is missing, it prints the install
command and stops.

Weight: Standard. A new attended command made of prose and tests. No money, auth or
data model.

Blocked by: owner decision D1; role-policy 01 (the Claude-native adapter resolves
stage routes through `## Roles`)

Status: ready-for-agent

- [ ] The autopilot skill has a `## /autopilot audit` section with bold step names **Scope** and **Dispatch**. Its first line says why it is autopilot's own.
- [ ] The scope rules resolve, in order: empty, existing path (with a note if it is also a ref), `uncommitted`, PR number or URL, `git rev-parse --verify` ref; otherwise stop.
- [ ] The `skill()` helper gains a glob for `~/.claude/plugins/cache/*/ponytail/*/skills`. A test runs the helper line in bash and resolves both ponytail skills, and skips when the plugin is absent.
- [ ] `ponytail-audit` and `ponytail-review` are on a `PONYTAIL` installed-check list in `tests/test_skills.py`, with a skip when the plugin is absent.
- [ ] The T3 guide's stage table has an `audit` row inheriting `heavy-review`. A test asserts it.
- [ ] The argument hint, the help table (one row) and README's commands table include `audit`. The help/subcommand test (or candidate 6's check) covers it.
- [ ] A test asserts the audit section names no write command (`gh pr merge`, `git commit`, `git push`).
- [ ] Each new test was seen red first (mutation via a scratchpad backup).
- [ ] Manual proof in the PR: `/autopilot audit` on this repo in plain Claude, and `/autopilot audit uncommitted` in a brownfield repo with no `docs/agents/`.
- [ ] `python3 -m pytest -q` green.

## Comments

- 2026-12-03: owner accepted every recommended decision (A–P in the planning thread); this ticket waits only on its `Blocked by:` tickets now.
