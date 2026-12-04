# 29: rule changes from the post-review-fixes run's retrospective

Status: needs-triage
Blocked by: None (items 5 and 6 edit build's **Security** step, which issue 30 may replace)
Source: the retrospective of run `pocock-orchestration-2026-12-03` (delegate `prf-1203-retro`), relayed as D5 in `.scratch/post-review-fixes/spec.md`, plus that spec's D2. The owner answered yes to both on 2026-12-03.

Each item traces to a review round or a slip the run paid for. The evidence is in the run's checkpoints under that spec's `## Comments`.

1. **A rule change returns its restatement list.** `CLAUDE.md`, "Working in this repo": a ticket or fix that changes a rule returns every other sentence in `skills/`, `README.md`, `GLOSSARY.md` and `docs/` that states or cites it, marked edited or standing, and the state of each caller of any step it changes. The lead rejects a report without the list. (Tickets 01 and 05 each lost a round to a missed restatement.)
2. **A reviewer's suggested fix is not a spec decision.** `skills/autopilot/SKILL.md`, `## Roles`, **Attempts**: a fixer brief gives a reviewer's finding as evidence and never its suggested fix as permission; before a brief allows `--force`, a delete or a kill, the lead greps the module's original spec. (Ticket 02 lost a round and its escalation to the lead's brief.)
3. **No doubt goes back to reviewers unresolved.** Build's **Build** step: a builder's or fixer's report may not hand reviewers a doubt; each doubt gets a TDD-worker test or a one-line reason first. (Ticket 06's blocker was flagged by its own builder.)
4. **Every exit path of a run script says why.** `CLAUDE.md`: in `skills/autopilot/bin/`, every nonzero exit prints one line saying why, no `2>/dev/null` on a command whose failure sets the exit code, and each new exit path gets a test.
5. **One security audit per PR, at the head.** Build's **Security** step and `T3.md`: a spec's machine rule naming a file is met by the PR-head run, not one run per ticket; `/adhd` stays per ticket; retry `start` once on `SNAPSHOT_RACE`.
6. **Attack detail stays private everywhere the lead writes.** Build's **Security** step: the rule also covers `/adhd` and review findings about a guard or runner script, in PR bodies, review comments, commit messages and tracker checkpoints, and each reviewer brief carries the sentence.
7. **Which fixers count toward the cap.** "After 5 fixer runs per PR" counts only fixers dispatched after the PR exists; tickets keep their own three-attempt cap. (The run counted five ticket-stage fixers and left the PR review with none.)
8. **"Adds no code" is defined** (D2). The TDD exemption's reviewer check reads: the diff touches no source, script, config or test file.

➡️ Recommended: `enhancement`, `ready-for-agent`. Items 1–4, 7 and 8 can be built now. Items 5 and 6 wait on issue 30, because they edit the step it decides. Each rule gets a `tests/test_skills.py` test that fails when the rule is deleted.

## Comments
