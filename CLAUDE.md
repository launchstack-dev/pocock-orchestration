# pocock-orchestration

A global `/autopilot` skill: a thin sequencer over gstack, Matt Pocock's skills
and pstack. See [README.md](README.md).

`skills/autopilot/` and `skills/flows/` are symlinked into `~/.claude/skills/`, so
edits on the checked-out branch are live immediately.

## Working in this repo

- `python3 -m pytest -q` checks that every skill `SKILL.md` names is still
  installed. Run it after upgrading any pack. pstack checks skip until its
  plugin is installed; set `AUTOPILOT_REQUIRE_PSTACK=1` to make them fail.
- Cite each step by name (for example, build's **Prove**). The test suite rejects citations by number.
- Add a rule to `SKILL.md` only when no pack skill does the job, and say so in
  the line. Today that is Ask (who answers when the user is absent: the charter's tiers, the panel and the arbiter), the merge gate, filing architecture findings, `/autopilot run`, the pstack skip rule, ticket weight, the role policy (`## Roles`: dispatch, attempts and escalation, the run record, the TDD-worker handoff), the verify skill's staleness rule (pstack refreshes but never says when), and the `flows` skill (no pack maps user flows before grilling).
- The previous engine (frontier script, modes, gates) is in git history before
  the `autopilot/thin` branch.

## Agent skills

### Issue tracker

Issues live as markdown files under `.scratch/<feature>/`. See
`docs/agents/issue-tracker.md`.

### Triage labels

The five canonical roles, unchanged. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context. See `docs/agents/domain.md`.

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
- Proof → the repo's verify-* skill and /pstack:blast-radius · security → /cso
- Ship (open or update a PR from a branch) → /ship, Claude Code's built-in: opens the PR, reviews it, watches it until merged, never merges. gstack's VERSION/CHANGELOG pipeline is /gstack-ship.
- Deploy (merge and release to production) → /land-and-deploy, which runs the repo's deploy script, then /canary
- Inside /autopilot build, PRs come from implement-spec and merge through the merge gate. /ship is not called there.
- Long unattended run (plan → build from goals) → fable-prompt-engine writes docs/agents/charter.md and the /goal; /autopilot run executes it
- Human only: /office-hours, /autoplan, /pstack:arena
- Not used here: /review, /investigate, /spec, /build-check (gstack's old /verify)
