#!/usr/bin/env bash
# PreToolUse hook (Bash): hard stops for unattended `/autopilot run` sessions.
# Fires only when the session was launched with AUTOPILOT_RUN=1, so interactive
# deploys keep working. Reads the full command text, so it also catches `bash -c`.
[ "${AUTOPILOT_RUN:-}" = 1 ] || exit 0
cmd=$(jq -r '.tool_input.command // empty')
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
    echo "autopilot run hard stop: don't run this. Put it on the decision list with the exact command and a recommended answer: $cmd" >&2
    exit 2
  fi
done
exit 0
