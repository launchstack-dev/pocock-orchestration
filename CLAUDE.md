# pocock-orchestration

A global `/autopilot` skill: a thin sequencer over gstack, Matt Pocock's skills
and pstack. See [README.md](README.md).

`skills/autopilot/` and `skills/flows/` are symlinked into `~/.claude/skills/`, so
edits on the checked-out branch are live immediately.

## Working in this repo

- `python3 -m pytest -q` checks that every skill `SKILL.md` names is still
  installed. Run it after upgrading any pack. pstack checks skip until its
  plugin is installed; set `AUTOPILOT_REQUIRE_PSTACK=1` to make them fail.
- Test runs cost compute on a shared machine, so run the smallest set that
  proves the change. `tests/test_skills.py` (prose, about 1 s) is the loop
  for skill text. `tests/test_acceptance.py` and `tests/test_run_guard.py`
  spawn processes (about 20 s); run them only when `skills/autopilot/bin/` or
  those files change. The full suite runs once per push, by whoever pushes,
  and its last line goes in the commit message. Reviewers and rechecks run
  only the test files their diff touches and cite that line for the rest.
  Set `TMPDIR` outside any checkout.
- Cite each step by name (for example, build's **Prove**). The test suite rejects citations by number.
- A ticket or fix that changes a rule returns its restatement list: every other sentence in `skills/`, `README.md`, `GLOSSARY.md` and `docs/` that states or cites the rule, each marked edited or standing, and the state of each caller of any step it changes. The lead rejects a report without the list.
- In `skills/autopilot/bin/`, every nonzero exit prints one line saying why, with no `2>/dev/null` on a command whose failure sets the exit code, and each new exit path gets a test.
- **Ask is frozen** (owner, 2026-12-04). Add no tier, size, role or rule to `## Ask` beyond `.scratch/decision-criteria/spec.md` until a product run's final report shows its decision counts. The skill doubled in three days and nothing had measured the new rules on a real build.
- Write a spec for this repo at product level, in a few sentences per rule. One that would send the owner more than five questions is too detailed: re-scope it.
- Add a rule to `SKILL.md` only when no pack skill does the job, and say so in
  the line. Today that is Ask (who answers when the user is absent: the sizer, the charter's tiers, the panel and the arbiter), the merge gate, filing architecture findings, `/autopilot run` and its launch, the pstack skip rule, ticket weight, the role policy (`## Roles`: dispatch, attempts and escalation, the run record, the TDD-worker handoff), the verify skill's staleness rule (pstack refreshes but never says when), and the `flows` skill (no pack maps user flows before grilling).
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
- Proof → the repo's verify-* skill and /pstack:blast-radius · security → /security-review
- Ship (open or update a PR from a branch) → /ship, Claude Code's built-in: opens the PR, reviews it, watches it until merged, never merges. gstack's VERSION/CHANGELOG pipeline is /gstack-ship.
- Deploy (merge and release to production) → /land-and-deploy, which runs the repo's deploy script, then /canary
- Inside /autopilot build, PRs come from implement-spec and merge through the merge gate. /ship is not called there.
- Long unattended run (plan → build from goals) → /autopilot launch, which starts /autopilot run; fable-prompt-engine holds the prompting guidance
- Human only: /office-hours, /autoplan, /pstack:arena
- Not used here: /review, /investigate, /spec, /build-check (gstack's old /verify)
