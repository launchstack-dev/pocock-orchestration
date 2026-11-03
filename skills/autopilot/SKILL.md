---
name: autopilot
description: Sequences gstack, Matt Pocock and pstack skills through plan → build → harden. Plan and harden are attended; build runs unattended to a merged PR when proof and an independent review pass.
argument-hint: "plan | build | harden  [repo]  [--effort lite|standard|heavy]"
disable-model-invocation: true
---

# Autopilot

A thin sequencer. Each phase calls one pack skill. Every rule below belongs to one of the packs, except the **arbiter** and the **merge gate**, which are autopilot's own.

**Calling skills.** gstack skills go through the Skill tool. Pocock and pstack skills are user-only (`disable-model-invocation`), so read their `SKILL.md` and follow it. That is Pocock's `chief-of-staff` pattern, and it is what pstack's Claude Code adapter prescribes.

```bash
skill() { for d in ~/.claude/skills ~/.agents/skills ~/.claude/plugins/*/*/pstack*/skills ~/.claude/plugins/cache/*/pstack*/*/skills; do [ -f "$d/$1/SKILL.md" ] && echo "$d/$1/SKILL.md" && return; done; echo "missing: $1" >&2; return 1; }
```

## `/autopilot plan` — attended, one context

Phases 1–3 share one conversation, because `to-spec` builds the spec from the conversation itself.

1. **Scope.** Run gstack `/office-hours`. It hands off to `/plan-eng-review` itself, so don't call that again. Then run Pocock `grill-with-docs`, which writes `GLOSSARY.md` and ADRs.
2. **Design.** Use Pocock `codebase-design` as the vocabulary.
   - For UI, use gstack `/design-consultation`, or `/design-shotgun` if you are at the browser board.
   - Check the shape against pstack's design red flags (`architect/references/design-red-flags.md`).
   - Never run `/architect` itself. Its implement phase writes code with no checkpoint.
3. **Spec and slice.** Run Pocock `to-spec`, then `to-tickets`.
   - The seams agreed in `to-spec` are the seams `tdd` uses later. That is what lets build run unattended.
   - Tag each ticket's effort as Lite, Standard or Heavy. Heavy means money, auth or the data model.

## `/autopilot build` — unattended

Set `GSTACK_SESSION_KIND=spawned`.

4. **Build.** Run Pocock `implement-spec`. It works through every ticket using `tdd` in a worktree, merges each onto one integration branch, runs `code-review`, applies one fixer and opens the PR.
5. **Prove.** Run the repo's `verify-<app>` skill against the running app. The skill comes from `/pstack:create-verification-skill`, and its evidence is screenshots or a trace. Then run `/pstack:blast-radius` on the diff.
   - If the repo has no `verify-<app>`, Prove is **skipped**. Say so, and leave the PR waiting for the user.
   - Never substitute gstack `/verify`, which edits code.
6. **Independent review.** A **separate session** reviews the PR. Start it fresh with `claude -p`, carrying no context from this run.
   - It runs Pocock `code-review` on the PR against its base.
   - It posts the result as a PR review (`gh pr review`).
   - On Heavy tickets it also runs `/pstack:interrogate`, which reports problems and never fixes them.
7. **Security.** Run gstack `/cso --diff` when the diff touches auth, payments, email or secrets. Any finding goes to the user, never to an automatic fix.

**The arbiter** (autopilot's own). After any failed Prove, review or security check, a fresh agent decides what happens next. It receives the spec, the tickets and the findings from every round so far, and picks one of:
- **continue** — one fresh fixer, then phases 5–7 again;
- **park** — the PR waits for the user, with the findings;
- **scrap** — back to plan phase 2. This is `/architect`'s scrap rule: two departures of the same kind, or casts needed to compile.

The hard cap is **5** fixer runs per PR. The failure after that parks it.

**The merge gate** (autopilot's own). Merge only when all of these hold on the PR's current head:
- Prove passed;
- the independent review is clean;
- `/cso` is clean, if it ran;
- the repo's CI entry point is green locally.

Then run `gh pr merge <n> --squash --match-head-commit <sha>`. Deploys stay with the user, through `/land-and-deploy` and `/canary`.

**Hard stops, which wait for the user:** database migrations, anything that emails real customers, production config, secrets, and any irreversible action. None of these merge unattended.

## `/autopilot harden` — attended

8. **Harden.** Run `/pstack:reflect`, which waits for your approval. Then run `/pstack:correct`, which turns repeat mistakes into types, lint or tests. Workflow changes go through the `github-actions-budget` skill.

## Effort

| Level | Runs |
|---|---|
| Lite | 3 → 4 → 5 → merge gate |
| Standard | everything |
| Heavy | everything, plus `/pstack:interrogate` and design-it-twice (`codebase-design`'s DESIGN-IT-TWICE.md) |

## Report

At the end of a run, report:
- merged PRs;
- parked PRs, with the arbiter's reason;
- skipped proofs;
- decisions waiting on the user;
- hard stops hit.

**Simplicity wins.** pstack's "smallest change that fixes it" overrides gstack's "build the complete version".
