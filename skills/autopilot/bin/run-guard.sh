#!/usr/bin/env bash
# PreToolUse hook (Bash): hard stops while an unattended `/autopilot run` is active.
# The run writes <git common dir>/autopilot-run on its first turn and removes it
# when it stops, so the guard covers every session and worktree of that repo and
# nothing else. Reads the full command text, so it also catches `bash -c`.

# Each pair contains a category name and its extended regex.
stops=(
  deploy '(void|wrangler|cf)[[:space:]]+deploy|(bun|npm|pnpm|yarn)[[:space:]]+(run[[:space:]]+)?deploy|deploy\.sh' # production deploys and deploy scripts
  remote-data '(wrangler|void)[[:space:]]+([^|;&]*[[:space:]])?--remote([^[:alnum:]_-]|$)|migrat[^|;&]*(--remote|--prod|production)' # remote data commands and production migrations
  secrets '(void|wrangler)[[:space:]]+secret[[:space:]]+(put|delete)|infisical[[:space:]]+secrets' # secrets operations
  live-money 'stripe-live|stripe[^|;&]*--live' # live Stripe operations
  force-push 'git[[:space:]]+push[^|;&]*(--force|[[:space:]]-f([[:space:]]|$))' # force pushes
  push-to-main 'git[[:space:]]+push[^|;&]*[[:space:]:](main|master)([[:space:]]|$)' # pushes to the default branch
  admin-merge 'gh[[:space:]]+pr[[:space:]]+merge[^|;&]*--admin' # bypassing branch protection
)
if [[ ${1:-} == status ]]; then
  printf 'stops:'
  for ((i = 0; i < ${#stops[@]}; i += 2)); do
    printf ' %s' "${stops[i]}"
  done
  printf '\n'
  exit 0
fi

# Recover the cwd even when the command field is invalid, using one jq call.
parsed=false
{
  IFS= read -r -d '' dir && IFS= read -r -d '' cmd && parsed=true
} < <(jq -sj '
  def field: strings | select(contains("\u0000") | not) | ., "\u0000";
  select(length == 1) | .[0] | objects |
  ((.cwd // "") | field), (.tool_input.command | field)
' 2>/dev/null)
common=$(git -C "${dir:-.}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
marker=$common/autopilot-run
[[ -e $marker || -L $marker ]] || exit 0

block() {
  printf "autopilot run hard stop [%s] (run: %s): don't run this. Put it on the decision list with the exact command and a recommended answer. If no run is active, delete %s. %s\n" \
    "$1" "${run:-unknown}" "$marker" "$2" >&2
  exit 2
}
[[ -f $marker && -r $marker ]] && run=$(<"$marker") || block guard 'Cannot read the run marker.'
[[ $parsed == true ]] || block guard 'Cannot parse the hook payload.'
for ((i = 0; i < ${#stops[@]}; i += 2)); do
  if printf '%s' "$cmd" | grep -Eq -- "${stops[i+1]}"; then
    block "${stops[i]}" "Command: $cmd"
  fi
done
exit 0
