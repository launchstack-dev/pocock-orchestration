# 03: Codex adapter for the run guard (pending owner)

Status: ready-for-agent
Blocked by: 02; the owner's yes on decision 1 in the spec (it adds a new seam and a global Codex config change)
Weight: Heavy — it adds a new seam, is security-critical, crosses harnesses, edits global config, and starts from unverified hook semantics.

## Parent

`.scratch/hard-stops/spec.md`

## What to build

Codex shell calls go through the same run guard, so the harness seam gets its second adapter. The owner's routes put builders, fixers and triage on Codex, so unattended T3 runs become possible.

1. **Prove the hook contract first,** on the installed codex-cli. Use a scratch CODEX_HOME and a throwaway PreToolUse hook that logs its stdin, and find out:
   - the tool name Codex sends for shell calls;
   - whether `tool_input.command` is a string or an argv array;
   - whether exit 2 with stderr blocks, or only `hookSpecificOutput.permissionDecision = "deny"` does;
   - where a user-level `hooks.json` lives;
   - whether a T3-launched Codex child loads it.

   Attach the logged payload and the blocked-call output as evidence. If Codex can't block a shell call from a user hook, stop and report. Don't fall back to execpolicy prefix rules: they can't express these patterns or run scoping.
2. **Hook mode** accepts the Codex payload, joining an argv array if that's what Codex sends, and blocks with whatever signal Codex honours. The Claude behaviour stays unchanged.
3. **`status codex`** reports registration from the proven config location.
4. **Setup's once-per-machine step** shows and adds the Codex hook entry in the same single ask as the Claude hook. This is global config, so it needs the owner's explicit yes.

## Acceptance criteria

- [ ] The probe evidence (logged payload and the blocked call) is attached in this ticket's `## Comments`.
- [ ] A test replays the recorded Codex payload for `wrangler deploy` through hook mode with a run active, and gets a block. A routine command from the same payload shape passes.
- [ ] `status codex` exits 0 with a temp HOME holding the registered entry, and 1 without it.
- [ ] T3.md's unattended precondition passes for a route set that uses Claude and Codex once both are registered.
- [ ] The script stays around 60 lines or fewer, or the ticket explains the overage. `python3 -m pytest -q` is green.
- 2026-12-03: owner accepted every recommended decision; this ticket waits only on its `Blocked by:` tickets now.
