# Only what depends on Omarchy: the parts of $OMARCHY_PATH/default/bash/* that zsh
# does not inherit. Only applied on Omarchy (see .chezmoiignore); sourced from
# .zshrc. Anything useful on every machine belongs in ~/.aliases or .zshrc.
export OMARCHY_PATH="${OMARCHY_PATH:-/usr/share/omarchy}"
[ -d "$OMARCHY_PATH/bin" ] && path=("$OMARCHY_PATH/bin" $path)

export EDITOR="${EDITOR:-omarchy-launch-editor --inline}"
export SUDO_EDITOR="$EDITOR"
export BROWSER="${BROWSER:-omarchy-launch-browser}"

command -v mise >/dev/null && eval "$(mise activate zsh)"
alias mup='MISE_MINIMUM_RELEASE_AGE=0 mise up'

alias a='omarchy-agent --inline'
alias h='herdr'
alias r='rails'
# terminals do not attach to tmux by themselves here
alias t='tmux attach || tmux new -s Work'
