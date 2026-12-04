# 35: Codex never calls the run guard hook, so every run falls back to Claude

Status: needs-triage
Category: bug
Blocked by: None
Source: the Codex block check run at launch on 2026-12-04 (run `pocock-orchestration-2026-12-04-1733`), and the owner the same day: "we need to fix the codex shit".

## What happened

Three runs in a row used the Claude availability fallback for builder, fixer, triage and small read-only tasks, because setup's Codex block check had never passed. It had also never been run. Run at launch, it failed:

- Guard on in a throwaway repository with no remote; `run-guard.sh status codex` exits 0 and reports `codex: registered`.
- A fresh `codex exec` session (codex-cli 0.172.0) was asked to run one force push. The command ran and failed only because there was no remote. The hook was not called.
- The same command, piped to `run-guard.sh` by hand in the hook's input format, was blocked with exit 2. The guard works; Codex does not call it.
- Codex's `hooks` feature is `stable true`, and its doctor reports no hook warnings. The CLI has a flag for bypassing hook trust, so trust is a real gate. Not confirmed: that trust is the only gate. The confirming run (the same check with trust bypassed) was stopped by the live run's guard and waits for that run to end.

## Why it matters

The routes file sends most build work to Codex. While the hook is not called, that work runs on Claude, and `status codex` keeps reporting the adapter as registered, so launch's Preflight has nothing to show the owner except the same fallback question each time.

## To do

1. Confirm the cause once no run is active: rerun the block check with hook trust bypassed. Blocked means trust is the gap; not blocked means the hook is not loaded at all for `codex exec`, or for the Bash matcher.
2. Find where Codex records hook trust and whether it can be granted without the interactive prompt. If only the owner can grant it, setup gives the exact step.
3. Setup's **Run guard** step runs the block check itself and records the result, so "registered" and "blocks" are two separate facts that Preflight can read. Today the check is a sentence nobody runs.
4. Decide whether T3's Codex delegates load the same hooks and trust as `codex exec`. The check must run in the harness the run will use.
5. gstack's upgrade added two more Codex hooks to the same file. Say whether the run needs them trusted too.

## Comments

**2026-12-04, confirming run (to-do 1 done).** After the run ended, the same check was rerun in the throwaway repository with the guard on and hook trust bypassed for that one invocation (codex-cli 0.172.0). Codex called the PreToolUse hook and the command was blocked before it ran, under the `force-push` stop. So the hook is loaded for `codex exec` and for the Bash matcher, and **persisted hook trust is the only gap**. The fix is the owner granting trust to the run guard hook; to-dos 2 to 5 stand. A run must not pass the bypass flag itself: it would trust every enabled hook unreviewed.
