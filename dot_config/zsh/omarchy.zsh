# Omarchy glue for zsh: the parts of $OMARCHY_PATH/default/bash/* that zsh does
# not inherit. Only applied on Omarchy (see .chezmoiignore); sourced from .zshrc.
export OMARCHY_PATH="${OMARCHY_PATH:-/usr/share/omarchy}"
[ -d "$OMARCHY_PATH/bin" ] && path=("$OMARCHY_PATH/bin" $path)

export EDITOR="${EDITOR:-omarchy-launch-editor --inline}"
export SUDO_EDITOR="$EDITOR"
export BROWSER="${BROWSER:-omarchy-launch-browser}"
if command -v bat >/dev/null; then
  export MANROFFOPT="-c"
  export MANPAGER="sh -c 'col -bx | bat -l man -p'"
fi

command -v mise >/dev/null && eval "$(mise activate zsh)"

# File system (~/.aliases is sourced after this and wins for ls/ll/la/l)
if command -v eza >/dev/null; then
  alias lsa='eza -lah --group-directories-first --icons=auto'
  alias lt='eza --tree --level=2 --long --icons --git'
  alias lta='lt -a'
fi
alias ff="fzf --preview 'bat --style=numbers --color=always {}'"
alias eff='$EDITOR "$(ff)"'
open() { xdg-open "$@" >/dev/null 2>&1 &! }

alias ..='cd ..'
alias ...='cd ../..'
alias ....='cd ../../..'

# Tools
alias a='omarchy-agent --inline'
alias c='opencode --auto'
alias cx='printf "\033[2J\033[3J\033[H" && claude --permission-mode auto'
alias cy='codex --approve-for-me'
alias d='docker'
alias r='rails'
alias t='tmux attach || tmux new -s Work'
alias h='herdr'
alias mup='MISE_MINIMUM_RELEASE_AGE=0 mise up'
n() { if [ "$#" -eq 0 ]; then command nvim . ; else command nvim "$@"; fi; }

# Git
alias g='git'
alias gcm='git commit -m'
alias gcam='git commit -a -m'
alias gcad='git commit -a --amend'
