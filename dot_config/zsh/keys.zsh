# Alt+/ opens a floating list of all zsh and tmux keys (~/.local/bin/keys-popup).
# _keys_cache saves this shell's bindings for it; .zshrc calls it once the plugins
# have loaded, so that prefix ? in tmux can list them too.

# Better text for the widgets that are used most; others show their own name
typeset -gA _keys_text=(
  accept-line                    'Run the command'
  accept-and-hold                'Run the command and keep it on the line'
  autosuggest-accept             'Accept the suggestion'
  backward-char                  'Move back one character'
  backward-delete-char           'Delete the character before the cursor'
  backward-kill-word             'Delete the word before the cursor'
  backward-word                  'Move back one word'
  beginning-of-line              'Go to the start of the line'
  capitalize-word                'Capitalize the word'
  clear-screen                   'Clear the screen'
  copy-prev-word                 'Repeat the previous word'
  delete-char                    'Delete the character under the cursor'
  delete-char-or-list            'Delete the character, list completions, or exit on an empty line'
  digit-argument                 'Repeat count for the next key'
  down-case-word                 'Make the word lowercase'
  down-line-or-history           'Next line or command'
  end-of-line                    'Go to the end of the line'
  exchange-point-and-mark        'Jump between the cursor and the mark'
  execute-named-cmd              'Run an editor command by name'
  expand-or-complete             'Complete'
  forward-char                   'Move forward one character'
  forward-word                   'Move forward one word'
  fzf-cd-widget                  'Find a folder and cd into it (fzf)'
  fzf-completion                 'Complete (after ** with fzf)'
  fzf-file-widget                'Find files and insert their paths (fzf)'
  fzf-history-widget             'Search the command history (fzf)'
  fzf-tab-complete               'Complete, choosing with fzf'
  history-search-backward        'Previous command starting with the same word'
  history-search-forward         'Next command starting with the same word'
  insert-last-word               'Insert the last word of the previous command'
  keys-popup                     'Show all keys'
  kill-line                      'Delete to the end of the line'
  kill-whole-line                'Delete the whole line'
  kill-word                      'Delete the word after the cursor'
  push-line                      'Set the line aside until after the next command'
  quote-line                     'Quote the whole line'
  quoted-insert                  'Insert the next key literally'
  run-help                       'Open the manual for the command'
  send-break                     'Cancel the line'
  set-mark-command               'Set the mark (start a selection)'
  transpose-chars                'Swap the last two characters'
  transpose-words                'Swap the last two words'
  undo                           'Undo'
  up-case-word                   'Make the word uppercase'
  up-line-or-history             'Previous line or command'
  which-command                  'Show what the command is'
  yank                           'Paste the last deleted text'
  yank-pop                       'Cycle through deleted text after a paste'
)

# Lines are: key as hex bytes, readable key, description
_keys_cache() {
  emulate -L zsh
  setopt extended_glob
  local line seq raw widget pretty rest c hex file="${XDG_CACHE_HOME:-$HOME/.cache}/zsh/keys"
  local -a rows
  local -A bound seen names=(
    '[A' Up '[B' Down '[C' Right '[D' Left 'OA' Up 'OB' Down 'OC' Right 'OD' Left
    '[H' Home '[F' End 'OH' Home 'OF' End '[1~' Home '[4~' End '[2~' Insert '[3~' Delete
    '[5~' PageUp '[6~' PageDown '[Z' Shift+Tab
  )
  for line in ${(f)"$(bindkey)"}; do
    seq=${(Q)line% *} widget=${line##* }
    # skip ranges of keys ("a"-"z") and what is not a key a person presses
    [[ $line == \"*\"-\"*\"\ * || $widget == (self-insert|bracketed-paste|undefined-key) ]] && continue
    bound[${(g:c:)seq}]=$widget
  done
  for raw in ${(ko)bound}; do
    widget=$bound[$raw] rest=$raw pretty=
    # zsh binds Alt+B as well as Alt+b: list such pairs once
    [[ $raw == $'\e'[A-Z] && $bound[${(L)raw}] == $widget ]] && continue
    while [[ -n $rest ]]; do
      [[ -n $pretty && $pretty != *Alt+ ]] && pretty+=' '
      if [[ $rest == $'\e'?* && -n $names[${rest[2,-1]}] ]]; then
        pretty+=$names[${rest[2,-1]}]
        break
      fi
      c=$rest[1] rest=${rest[2,-1]}
      case $c in
        ($'\e') [[ -n $rest ]] && pretty+=Alt+ || pretty+=Esc ;;
        ($'\t') pretty+=Tab ;;
        ($'\r') pretty+=Enter ;;
        ($'\n') pretty+=Ctrl+j ;;
        ($'\x7f') pretty+=Backspace ;;
        (' ') pretty+=Space ;;
        ($'\0') pretty+=Ctrl+Space ;;
        ([[:cntrl:]]) pretty+="Ctrl+${(L)${(V)c}#^}" ;;
        (*) pretty+=$c ;;
      esac
    done
    [[ -n $seen[$pretty/$widget] ]] && continue
    seen[$pretty/$widget]=1
    hex=
    for c in ${(s::)raw}; do
      printf -v c '%02x' "'$c"
      hex+="${hex:+ }$c"
    done
    rows+=("$hex"$'\t'"$pretty"$'\t'"${_keys_text[$widget]:-${${widget##_#}//[-_]/ }}")
  done
  [[ -d ${file:h} ]] || mkdir -p "${file:h}"
  # write and rename: other shells may read or write it at the same time
  print -rl -- $rows >| "$file.$$" && mv -f "$file.$$" "$file"
}

keys-popup() {
  local hex
  _keys_cache
  hex=$(~/.local/bin/keys-popup zsh </dev/tty)
  zle reset-prompt
  # hand the key to the line editor as if it was typed
  [[ -n $hex ]] && zle -U -- "${(g::):-\\x${hex// /\\x}}"
}
zle -N keys-popup
bindkey '^[/' keys-popup
