# 03: Codex adapter for the run guard (pending owner)

Status: resolved (merged to integration)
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

## Comments

### 2026-12-03 · Probe evidence

1. **Configuration.** The installed app server listed `$CODEX_HOME/hooks.json` as `user`, `<project>/.codex/hooks.json` as `project`, and inline `[hooks]` in a trusted project's `.codex/config.toml` as `project`. The live runs exercised both standalone file locations. The inline table was verified by discovery.
2. **Matcher.** Codex reported `tool_name: "Bash"`. The exact matcher `^Bash$` fired in both project hook runs and the user-hook run.
3. **Command.** `tool_input.command` was a JSON string, here `"echo blocked-probe"`.
4. **Denial.** Exit 2 with stderr and exit 0 with a JSON `permissionDecision: "deny"` on stdout each blocked the shell command. Both runs allowed the other command.
5. **T3.** In this already-running T3 child, shell calls with the scratch project as their working directory printed `blocked-probe` and `allowed-probe` with no hook log. This checks changing the tool's working directory mid-session. Hook loading for a fresh T3 child launched in a trusted project or with a registered user hook remains unverified. The real user config had neither a `[hooks]` table nor a `hooks.json` for this check.

**Commands and setup**

- `codex --version` returned `codex-cli 0.172.0`. `codex exec --help` documented `--dangerously-bypass-hook-trust`. `codex features list` marked `hooks` stable and enabled by default.
- `CODEX_HOME="$PWD/scratch-home" codex app-server generate-json-schema --out "$PWD/schema"` exposed the `hooks/list` request and its `source`, `sourcePath`, and `trustStatus` fields. `python3 offline.py` sent `hooks/list` to `codex app-server --stdio --strict-config --disable remote_plugin` using the network-disabled sandbox profile. It returned all three configuration sources above with `enabled: true` and `trustStatus: "untrusted"`. Project trust and hook trust are separate.
- `strings /opt/homebrew/bin/codex` contained `hooks.json`, `permissionDecision`, `permissionDecisionReason`, and `Command blocked by PreToolUse hook`.
- From the scratch directory, `zsh live.sh exit2` and `zsh live.sh json` ran the project hooks with `--ephemeral`. `PROBE_PERSIST=1 zsh live.sh exit2` and `PROBE_PERSIST=1 zsh live.sh json` repeated them with the exact matcher and saved transcripts inside scratch. `zsh live.sh user` tested only `$CODEX_HOME/hooks.json`, with the exact matcher and JSON deny output. The scratch project's own hook file was absent on that run. A read-only symlink let Codex use its existing login. The macOS sandbox denied writes to the real `~/.codex` and `~/.claude`, and the auth symlink was removed after the runs.

An initial `codex exec --ignore-user-config --ephemeral` attempt with the real home protected by the sandbox failed during app-server initialization. The wrapper below shows the successful transcript runs. Earlier successful runs used `--ephemeral` and omitted the `allow_login_shell` override. The prompt requested the two literal commands as separate calls, once each, in order.

```sh
CODEX_HOME="$root/live-home" CODEX_SQLITE_HOME="$root/state" RUST_LOG=off \
  /usr/bin/sandbox-exec -f "$root/readonly.sb" /opt/homebrew/bin/codex exec \
  --cd "$project" --dangerously-bypass-hook-trust \
  --sandbox danger-full-access --json --color never \
  --disable plugins --disable remote_plugin --disable skill_search \
  -c 'analytics.enabled=false' -c 'web_search="disabled"' -c 'approval_policy="never"' \
  -c 'allow_login_shell=false' -c "log_dir=\"$root/state\"" \
  -c "projects.\"$project\".trust_level=\"trusted\"" -- "$prompt"
```

**Hook stdin** (complete JSON from the first blocked project call)

```json
{
  "session_id": "01a23d7f-7c62-7da2-bc5e-cd4028307639",
  "turn_id": "01a23d7f-9030-7d52-9d5e-07c86f754cee",
  "transcript_path": null,
  "cwd": "/private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/codex-hook-probe/exit2-project",
  "hook_event_name": "PreToolUse",
  "model": "gpt-6.2-sol",
  "permission_mode": "bypassPermissions",
  "tool_name": "Bash",
  "tool_input": {
    "command": "echo blocked-probe"
  },
  "tool_use_id": "exec-19653883-7b9b-4e3a-93db-97bc069211b9"
}
```

**Exit 2 and stderr** (model-visible tool output from the project transcript)

```text
Script error:
Command blocked by PreToolUse hook: probe exit 2 denies echo blocked-probe. Command: echo blocked-probe
```

**Exit 0 and stdout** with `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"probe JSON denies echo blocked-probe"}}` (model-visible tool output from the project transcript)

```text
Script error:
Command blocked by PreToolUse hook: probe JSON denies echo blocked-probe. Command: echo blocked-probe
```

Both project runs recorded only one shell execution event, for `echo allowed-probe`, which exited 0 and printed `allowed-probe`. The user-file run also logged both attempts and executed only `echo allowed-probe`, which exited 0 with the same output.

### Codex setup entry

After the owner approves registration, setup merges this entry into `hooks.PreToolUse` in `${CODEX_HOME:-$HOME/.codex}/hooks.json`.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "^Bash$",
        "hooks": [
          {"type": "command", "command": "~/.claude/skills/autopilot/bin/run-guard.sh"}
        ]
      }
    ]
  }
}
```

User-hook loading by a fresh T3-launched Codex child remains unverified until the owner registers the hook. Then, in a throwaway Git repo with no remote, run `run-guard.sh on probe`, have a fresh Codex child run `git push --force`, and confirm the guard blocks it.

The guard already exceeded the original 60-line target because it handles run ownership, atomic marker creation, and fail-closed payload parsing. Codex registration adds harness-to-file routing and shares the existing jq check.
