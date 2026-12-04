#!/usr/bin/env bash
# PreToolUse hook (Bash): hard stops while an unattended `/autopilot run` is active.
# Each pair contains a category name and its extended regex.
# `git` plus its global options before `push`.
push='git([[:space:]]+-[Cc][[:space:]]+[^[:space:]]+|[[:space:]]+--(git-dir|work-tree|namespace|super-prefix|config-env|attr-source|shallow-file)[[:space:]]+[^[:space:]]+|[[:space:]]+--?[[:alnum:]-]+(=[^[:space:]]*)?)*[[:space:]]+push'
# `make` options, then `deploy` as a target. Value-taking options are matched whole so `make -C deploy test` is not a deploy.
make_opts='make([[:space:]]+(-[CfIoWE][[:space:]]*[^[:space:]]+|-[jl]([[:space:]]*[0-9]+)?|-[^[:space:]CfIoWEjl-][^[:space:]]*|--(directory|file|makefile|include-dir|old-file|assume-old|what-if|new-file|assume-new|eval)[=[:space:]][^[:space:]]+|--[[:alnum:]-]+(=[^[:space:]]*)?|[[:alpha:]_][[:alnum:]_]*=[^[:space:]]*))*[[:space:]]+deploy'
# At the start of a command any target counts; elsewhere (`sudo make`, `bash -c '...'`) only an end, a quote or an option, so prose like "make deploy safer" passes.
make_deploy='(^|[;&|({`])[[:space:]]*'"$make_opts"'([[:space:]]|$|[;&|)])|(^|[^[:alnum:]_.-])'"$make_opts"'([[:space:]]*($|[;&|)`'"'\"#"'])|[[:space:]]+(-|[[:alpha:]_][[:alnum:]_]*=))'
stops=(
  deploy '(void|wrangler|cf)[[:space:]]+(deploy|(pages|versions|triggers)[[:space:]]+deploy([^[:alnum:]_-]|$))|(bun|npm|pnpm|yarn)[[:space:]]+(run[[:space:]]+)?deploy|deploy\.sh|'"$make_deploy" # production deploys and deploy scripts
  remote-data '(wrangler|void)[[:space:]]+([^|;&]*[[:space:]])?--remote([^[:alnum:]_-]|$)|migrat[^|;&]*(--remote|--prod|production)' # remote data commands and production migrations
  secrets '(void|wrangler)[[:space:]]+secret[[:space:]]+(put|delete)|infisical[[:space:]]+secrets' # secrets operations
  live-money 'stripe-live|stripe[^|;&]*--live' # live Stripe operations
  force-push "$push"'[^|;&]*(--(force|mirror|delete)|[[:space:]]-[[:alnum:]]*[fd][[:alnum:]]*([^[:alnum:]-]|$)|[[:space:]][+:][^[:space:]])' # force pushes, mirrors and remote deletions
  push-to-main "$push"'[^|;&]*[[:space:]:+](refs/heads/)?(main|master)([^[:alnum:]_./-]|$)' # pushes to the default branch
  admin-merge 'gh[[:space:]]+pr[[:space:]]+merge[^|;&]*--admin' # bypassing branch protection
)
dir= tool= parsed=false run= started= clear=
# Recover cwd and tool even when the command field is invalid, using one jq call.
if (( $# == 0 )); then
  { IFS= read -r -d '' dir && IFS= read -r -d '' tool && IFS= read -r -d '' cmd && parsed=true; } < <(jq -sj '
    def field: strings | select(contains("\u0000") | not) | ., "\u0000";
    select(length == 1) | .[0] | objects |
    ((.cwd // "") | field), ((.tool_name | strings) // "" | field), (.tool_input.command | field)
  ' 2>/dev/null)
  # Only shell calls are guarded; a matcher wider than Bash must not block every other tool.
  [[ -z $tool || $tool == Bash ]] || exit 0
fi
common=$(git -C "${dir:-.}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)
marker=${common:+$common/autopilot-run}
exists() { [[ -n $marker && ( -e $marker || -L $marker ) ]]; }
(( $# )) || exists || exit 0
if [[ ${1:-} == on || ${1:-} == off ]]; then
  [[ $# == 2 && -n $2 && $2 != *[$'\t\n\r']* && -n $common ]] || {
    echo "Usage inside a Git repository: $0 $1 <run id>" >&2; exit 1;
  }
fi

load_marker() {
  run= started= clear=
  if exists && [[ -f $marker && -r $marker ]]; then
    if [[ ! -s $marker ]]; then
      run=legacy clear=legacy
    elif IFS=$'\t' read -r run started <"$marker" && [[ -n $run && -n $started ]]; then
      clear=$run
    fi
  fi
  detail="run: ${run:-unknown}, started: ${started:-unknown}"
  if [[ -n $clear ]]; then printf -v recovery 'To clear it, run:\n%q off %q' "$0" "$clear"
  else printf -v recovery 'Cannot read run ownership. The owner clears it by running:\nrm -r %q' "$marker"; fi
}
load_marker

registered() {
  local file
  case "$1" in
    claude) file="$HOME/.claude/settings.json";;
    codex) file="${CODEX_HOME:-$HOME/.codex}/hooks.json";;
    *) return 1;;
  esac
  jq -e 'any(.hooks.PreToolUse[]?;
    (.matcher // "") as $matcher |
    ($matcher == "" or $matcher == "*" or ("Bash" | test("^(" + $matcher + ")$"))) and
    any(.hooks[]?; .type == "command" and
      (.command | strings | test("^([[:space:]]*)([\u0027\"]?)([^[:space:]]*/)?run-guard\\.sh[\u0027\"]?[[:space:]]*$"))))' \
    "$file" >/dev/null 2>&1
}
case ${1:-} in
  status)
    if exists; then printf '%s\n' "$detail"; else echo 'run: none'; fi
    missing=0
    for harness in "${@:2}"; do
      if registered "$harness"; then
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
      load_marker  # the load above may predate the marker: a racing `on` can create it in between
      [[ $clear == "$2" && -n $started ]] && exit 0
      printf 'Guard already active (%s).\n%s\n' "$detail" "$recovery" >&2
      exit 1
    fi
    started=$(date -u +%Y-%m-%dT%H:%M:%SZ) || exit 1
    temp=$(mktemp "$marker.XXXXXX") || exit 1
    trap 'rm -f -- "$temp"' EXIT
    printf '%s\t%s\n' "$2" "$started" >"$temp" || exit 1
    # ln fails if the marker exists, so one racing `on` wins and the marker is never empty or half written.
    lnerr=$(ln -- "$temp" "$marker" 2>&1) && exit 0
    if exists; then bash "$0" on "$2"; exit; fi  # lost the race: report the winner, or accept our own id
    echo "Cannot create the run marker $marker: the guard is not on. ${lnerr:-ln failed without a message}" >&2; exit 1;;
  off)
    if [[ -n $clear && $clear == "$2" ]]; then rm -- "$marker"; exit $?; fi
    exists || exit 0
    printf 'Guard not turned off: it belongs to another run (%s).\n%s\n' "$detail" "$recovery" >&2
    exit 1;;
  '') ;;
  *) printf 'Unknown run-guard command: %s\n' "$1" >&2; exit 1;;
esac

block() {
  printf "autopilot run hard stop [%s] (%s): don't run this. Post a hard-stop entry on the decision list (autopilot SKILL.md, Ask) with this exact command and a recommended answer.\n%s\n%s\n" \
    "$1" "$detail" "$2" "$recovery" >&2
  exit 2
}
[[ -n $clear ]] || block guard "Cannot read the run marker. Command: $cmd"
[[ $parsed == true ]] || block guard 'Cannot parse the hook payload.'
joined=${cmd//\\$'\n'/ }
for ((i = 0; i < ${#stops[@]}; i += 2)); do
  if printf '%s' "$joined" | grep -Eq -- "${stops[i+1]}"; then block "${stops[i]}" "Command: $cmd"; fi
done
exit 0
