# 01: Claude's `/security-review` replaces `/cso`

Status: resolved via PR #22 (squash `ecc05b4`; ticket review clean at `efdde4e`)
Blocked by: None (can start immediately)
Weight: Standard. It changes the merge gate's security line.

## Parent

`.scratch/security-review/spec.md`

## What to build

Build's **Security** step runs Claude Code's `/security-review` on a private clone of the head with `origin/HEAD` pointed at the PR base, writes autopilot's own status line, and the merge gate merges only on CLEAN. Nothing in the repo names `/cso` any more. The spec's **Security review (01)** decisions are the contract; review-debt 30 and 29 items 5 and 6 are the sources.

## Acceptance criteria

- [x] Build's **Security** step names `/security-review`, the private clone, the head checkout and `git remote set-head origin <base>`, and the `claude -p` invocation from the spec.
- [x] The step defines the first line `Security review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`, and NOT ASSESSED covers a shell or git error in the output, an empty output and a nonzero exit.
- [x] A non-Claude review route gets the plain-request form with the same status line.
- [x] The merge gate's security line requires CLEAN for the head.
- [x] One security review per PR, at the head; a spec's machine rule naming a file is met by it; `/adhd` stays per ticket (29 item 5).
- [x] Findings about a guard or runner script, from the security review, `/adhd` or a code review, appear in PR bodies, review comments, commit messages and tracker files only as ID, severity and file:line, and each reviewer brief says so (29 item 6).
- [x] T3.md's stage row is `security-review`, inherits the selected review route and names build's **Security** step; T3.md's Security dispatch matches.
- [x] No `/cso`, `gstack-cso` or `cso` stage remains in `skills/`, `README.md`, `docs/`, `GLOSSARY.md` or `CLAUDE.md` (the routing block says `security → /security-review`). `cso` leaves the installed-skills list; the launcher tests go.
- [x] Each new rule has a `tests/test_skills.py` test that fails when the rule is deleted (mutation-checked).
- [x] `python3 -m pytest -q` is green.
