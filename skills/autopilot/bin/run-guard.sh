#!/usr/bin/env bash
# PreToolUse hook (Bash): hard stops while an unattended `/autopilot run` is active.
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
dir= parsed=false
# Recover cwd even when the command field is invalid, using one jq call.
if (( $# == 0 )); then
  { IFS= read -r -d '' dir && IFS= read -r -d '' cmd && parsed=true; } < <(jq -sj '
    def field: strings | select(contains("\u0000") | not) | ., "\u0000";
    select(length == 1) | .[0] | objects |
    ((.cwd // "") | field), (.tool_input.command | field)
  ' 2>/dev/null)
fi
common=$(git -C "${dir:-.}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)
marker=${common:+$common/autopilot-run}
exists() { [[ -n $marker && ( -e $marker || -L $marker ) ]]; }
if (( $# == 0 )); then exists || exit 0; fi
if [[ ${1:-} == on || ${1:-} == off ]]; then
  [[ $# == 2 && -n $2 && $2 != *[$'\t\n\r']* && -n $common ]] || {
    echo "Usage inside a Git repository: $0 $1 <run id>" >&2; exit 1;
  }
  # The shell retains fd 9 and its advisory lock until exit.
  exec 9>>"$marker.lock" || exit 1
  perl -e 'flock(STDIN, 2) or die "Cannot lock run marker: $!\n"' <&9 || exit 1
fi

run= started= clear=
if exists && [[ -f $marker && -r $marker ]]; then
  if [[ ! -s $marker ]]; then
    run=legacy clear=legacy
  elif IFS=$'\t' read -r run started <"$marker" && [[ -n $run && -n $started ]]; then
    clear=$run
  fi
fi
detail="run: ${run:-unknown}, started: ${started:-unknown}"
recovery='Cannot read run ownership'
[[ -z $clear ]] || printf -v recovery 'To clear it, run:\n%q off %q' "$0" "$clear"

case ${1:-} in
  status)
    if exists; then printf '%s\n' "$detail"; else echo 'run: none'; fi
    missing=0
    for harness in "${@:2}"; do
      if [[ $harness == claude ]] && jq -e 'any(.hooks.PreToolUse[]?;
        (.matcher // "") as $matcher |
        ($matcher == "" or $matcher == "*" or ("Bash" | test("^(" + $matcher + ")$"))) and
        any(.hooks[]?; .type == "command" and
          (.command | strings | test("^([[:space:]]*)([\u0027\"]?)([^[:space:]]*/)?run-guard\\.sh[\u0027\"]?[[:space:]]*$"))))' \
        "$HOME/.claude/settings.json" >/dev/null 2>&1; then
        printf '%s: registered\n' "$harness"
      else
        printf '%s: missing\n' "$harness"
        missing=1
      fi
    done
    printf 'stops:'
    for ((i = 0; i < ${#stops[@]}; i += 2)); do printf ' %s' "${stops[i]}"; done
    printf '\n'
    exit "$missing";;
  on)
    if exists; then
      [[ $clear == "$2" && -n $started ]] && exit 0
      printf 'Guard already active (%s).\n%s\n' "$detail" "$recovery" >&2
      exit 1
    fi
    started=$(date -u +%Y-%m-%dT%H:%M:%SZ) || exit 1
    temp=$(mktemp "$marker.XXXXXX") || exit 1
    trap 'rm -f -- "$temp"' EXIT
    printf '%s\t%s\n' "$2" "$started" >"$temp" && mv -- "$temp" "$marker" || exit 1
    exit 0;;
  off)
    [[ $clear != "$2" ]] || rm -- "$marker"
    exit $?;;
  '') ;;
  *) printf 'Unknown run-guard command: %s\n' "$1" >&2; exit 1;;
esac

block() {
  printf "autopilot run hard stop [%s] (%s): don't run this. Put it on the decision list with the exact command and a recommended answer.\n%s\n%s\n" \
    "$1" "$detail" "$2" "$recovery" >&2
  exit 2
}
[[ -n $clear ]] || block guard 'Cannot read the run marker.'
[[ $parsed == true ]] || block guard 'Cannot parse the hook payload.'
for ((i = 0; i < ${#stops[@]}; i += 2)); do
  if printf '%s' "$cmd" | grep -Eq -- "${stops[i+1]}"; then block "${stops[i]}" "Command: $cmd"; fi
done
exit 0
