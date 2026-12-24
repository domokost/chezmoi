#!/usr/bin/env bash
# Claude Code status line, Tar Dark theme (matches starship.toml and tmux.conf):
#   ▼ dir │ branch*+? │ worktree │ model │ ━━━━━━━━━━ 45k/200k 22% │ 5h 15% 3h15m │ 7d 22% 2d13h
# The 5h/7d subscription limits (used, time to reset) come with the first reply.
# Claude Code sends the session as JSON on stdin; wired up in settings.json.

fg() { printf '\033[38;2;%d;%d;%dm' "0x${1:0:2}" "0x${1:2:2}" "0x${1:4:2}"; }
accent=$(fg f06a44) ink=$(fg f3f0e8) text=$(fg d8d0bf) muted=$(fg 9a958a)
rule=$(fg 26272a) warning=$(fg ddb052) danger=$(fg f2839f)
bold=$'\033[1m' reset=$'\033[0m'
sep=" ${rule}│ "

# Unit separator, not tab: read would collapse empty fields
IFS=$'\x1f' read -r dir model used size h5 h5_reset d7 d7_reset < <(jq -r '
  .context_window as $c | ($c.current_usage // {}) as $u
  | [ (.workspace.current_dir // .cwd // ""),
      (.model.display_name // .model.id // ""),
      (($u.input_tokens // 0) + ($u.cache_creation_input_tokens // 0) + ($u.cache_read_input_tokens // 0)),
      ($c.context_window_size // 0),
      (.rate_limits.five_hour, .rate_limits.seven_day
        | (.used_percentage // "" | if type == "number" then floor else . end),
          (.resets_at // 0 | floor)) ]
  | map(tostring | gsub("[[:cntrl:]]"; "")) | join("\u001f")')
dir=${dir:-$PWD}

name=${dir##*/}
[[ $dir == "$HOME" ]] && name='~'
out="${accent}▼ ${bold}${ink}${name:-/}${reset}"

# --no-optional-locks: never block a git command Claude is running
g() { git --no-optional-locks -C "$dir" "$@" 2>/dev/null; }

if { read -r gitdir; read -r common; read -r top; } \
    < <(g rev-parse --path-format=absolute --git-dir --git-common-dir --show-toplevel) && [[ $top ]]; then
  branch='' oid='' mod='' staged='' untracked='' conflict=''
  while IFS= read -r line; do
    case $line in
      '# branch.oid '*) oid=${line#\# branch.oid } ;;
      '# branch.head '*) branch=${line#\# branch.head } ;;
      [12]' '*)
        [[ ${line:2:1} != . ]] && staged='+'
        [[ ${line:3:1} != . ]] && mod='*' ;;
      'u '*) conflict='=' ;;
      '? '*) untracked='?' ;;
    esac
  done < <(g status --porcelain=v2 --branch)
  [[ $branch == '(detached)' ]] && branch="@${oid:0:7}"
  out+="${sep}${muted}"$'\ue0a0'" ${branch}${warning}${conflict}${mod}${staged}${untracked}"
  # A linked worktree has its own git dir, apart from the common one
  [[ $gitdir != "$common" ]] && out+="${sep}${muted}"$'\U000f0645'" ${text}${top##*/}"
fi

human() {
  if (($1 >= 1000000)); then
    local tenths=$(($1 / 100000))
    ((tenths % 10)) && printf '%d.%dM' $((tenths / 10)) $((tenths % 10)) || printf '%dM' $((tenths / 10))
  elif (($1 >= 1000)); then printf '%dk' $(($1 / 1000))
  else printf '%d' "$1"; fi
}

# Sets $level to the colour for a percentage
set_level() {
  level=$text
  (($1 >= 70)) && level=$warning
  (($1 >= 90)) && level=$danger
}

# Without a suffix like " (1M context)": the size is shown next to it
[[ $model ]] && out+="${sep}${text}${model%% (*}"

if ((size > 0)); then
  # Not .used_percentage: it does not match the token counts shown next to it
  pct=$((used * 100 / size))
  set_level "$pct"
  cells=$(((pct + 9) / 10)) # round up, so any use shows
  ((cells > 10)) && cells=10
  full='━━━━━━━━━━'
  out+="${sep}${level}${full:0:cells}${rule}${full:cells} ${muted}$(human "$used")/$(human "$size") ${level}${pct}%"
fi

# limit LABEL USED_PERCENT RESET_EPOCH
limit() {
  [[ $2 ]] || return
  local left=$(($3 - EPOCHSECONDS)) eta=''
  if ((left >= 86400)); then eta=" $((left / 86400))d$((left % 86400 / 3600))h"
  elif ((left >= 3600)); then eta=" $((left / 3600))h$((left % 3600 / 60))m"
  elif ((left > 0)); then eta=" $((left / 60))m"; fi
  set_level "$2"
  out+="${sep}${muted}$1 ${level}$2%${muted}${eta}"
}
limit 5h "$h5" "$h5_reset"
limit 7d "$d7" "$d7_reset"

printf '%s%s\n' "$out" "$reset"
