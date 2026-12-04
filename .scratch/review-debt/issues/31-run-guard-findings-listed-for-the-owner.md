# 31: run guard findings listed for the owner by the security-review run

Status: needs-triage
Blocked by: None
Source: two `/adhd` reviews of `skills/autopilot/bin/run-guard.sh` and two ticket reviews, all from run `pocock-orchestration-2026-12-04-0418` (spec `.scratch/security-review/spec.md`, ticket 03, PR #22). The spec's machine rule says findings are "fixed in this PR or listed for the owner"; these are the listed ones.

This repo is public, so the commands are not written here. The detail is in the delegate threads `sr-1204-03-adhd-r1`, `sr-1204-03-adhd-r2`, `sr-1204-03-review-r1` and `sr-1204-03-review-r2`, and in the run's final message to the owner. Line numbers are at PR #22's head `e99a5c1`, except the A findings, which are at `06acfac`.

**From `/adhd` round 1 (the whole script at `06acfac`):**

1. A1 · high · `:7-9` · pre-existing, outside review-debt 28's named items: one CLI is covered by the deploy row only in part and by the remote-data and secrets rows not at all.
2. A2 · medium · `:8` (also `:10`, `:13`) · pre-existing: the patterns do not understand quoting.
3. A3 · medium · `:112-114` · pre-existing, review-debt 28 item 1 only partly closed: needs quoting awareness.
4. A4 · medium · `:7` · pre-existing: further deploy spellings.
5. A5 · medium · `:8-9` · pre-existing: further remote-data and secrets spellings, and other tools' secret commands.
6. A6 · medium · `:11-12` · pre-existing: a push that names no branch. It needs a branch lookup, so it is a design decision.
7. A7 · low · `:11-12` · pre-existing: further push spellings.
8. A8 · low · `:5` · pre-existing: needs quoting awareness (same as the quoted part of review R1-3).
9. A9 · low · `:11` · new in ticket 03, incomplete: needs quoting awareness (same as review R1-7).
10. A11 · low to medium · `:7-10` · pre-existing over-blocks: commands that only mention a guarded phrase, including the hard-stop entry that quotes the blocked command.
11. A12 · low · `:11` · new in ticket 03 and intended by review-debt 28 item 5: one kind of remote cleanup is now a hard stop. For the owner to confirm.
12. A13 · low · `:5`, `:11-12` · three pre-existing over-blocks and one new, unlikely one.
13. A14 · low · `:82-87`, `:97` · a fail-safe residual of the race fix when `on` races `off`, and two racing `off` calls (same as review R1-5, `:95-98`).
14. A15 · low · `:51-64` · pre-existing: `status` misreports some hook configurations.
15. A16 · low · `:26-29` · pre-existing: a variant of review-debt 28 item 6.

**From `/adhd` round 2 (ticket 03's fix, `06acfac..e99a5c1`):**

16. B1 · medium · `:9` · over-block: a quoted mention of one deploy command (same class as review R2-4).
17. B2 · low · `:9` · one spelling passes.
18. B3 · low · `:9` · spellings behind a command prefix pass (same class as review R2-2).
19. B4 · low · `:8` · four option spellings pass.
20. B5 · low · `:9` · a naming question for the owner: target names that start with the guarded word pass, as the allowed list requires today.
21. B6 · low · `:12` · pre-existing over-block of read-only commands, not a regression.

**From the ticket reviews:** R2-1 · low · `:7`; R2-3 · low · `:11` (unverified: wrangler is not installed on this machine); R2-5 · low · comments at `:8` and `:117`; R2-6 · low · `:7-9` (the pattern is long; the reviewer advises against extending it).

➡️ Recommended: `bug`, routed to the architecture plan together with review-debt 28 items 6 and 7. Most of these share one cause: the guard matches regular expressions against the raw command text, so it cannot tell a command from a quoted mention of one, and every new spelling needs a new alternative. A1 is the exception worth taking first as its own small ticket, because the owner's global instructions tell agents to prefer that CLI.
