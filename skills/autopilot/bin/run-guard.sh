#!/usr/bin/env bash
# PreToolUse hook (Bash): hard stops while an unattended `/autopilot run` is active.
# The run writes <git common dir>/autopilot-run on its first turn and removes it
# when it stops, so the guard covers every session and worktree of that repo and
# nothing else. Reads the full command text, so it also catches `bash -c`.
input=$(cat)
dir=$(printf '%s' "$input" | jq -r '.cwd // empty')
common=$(git -C "${dir:-.}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
[ -f "$common/autopilot-run" ] || exit 0
cmd=$(printf '%s' "$input" | jq -r '.tool_input.command // empty')
[ -n "$cmd" ] || exit 0
stops=(
  '(void|wrangler|cf)[[:space:]]+deploy'                       # production deploys
  '(bun|npm|pnpm|yarn)[[:space:]]+(run[[:space:]]+)?deploy'    # repo deploy scripts
  'deploy\.sh'
  'migrat[^|;&]*(--remote|--prod|production)'                  # migrations on real data
  '(void|wrangler)[[:space:]]+secret[[:space:]]+(put|delete)'  # secrets
  'infisical[[:space:]]+secrets'
  'stripe-live|stripe[^|;&]*--live'                            # live money
  'git[[:space:]]+push[^|;&]*(--force|[[:space:]]-f([[:space:]]|$))'
  'git[[:space:]]+push[^|;&]*[[:space:]:](main|master)([[:space:]]|$)'
  'gh[[:space:]]+pr[[:space:]]+merge[^|;&]*--admin'            # bypassing branch protection
)
for re in "${stops[@]}"; do
  if printf '%s' "$cmd" | grep -Eq -- "$re"; then
    echo "autopilot run hard stop (a run is active in this repo): don't run this. Post a hard-stop entry on the decision list (autopilot SKILL.md, Ask) with this exact command and a recommended answer. If no run is active, delete $common/autopilot-run. Command: $cmd" >&2
    exit 2
  fi
done
exit 0
