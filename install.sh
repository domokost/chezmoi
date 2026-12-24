#!/usr/bin/env bash
# One-line installer for these dotfiles.
#
#   curl -fsSL https://raw.githubusercontent.com/domokost/chezmoi/main/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/domokost/chezmoi/main/install.sh | bash -s -- --server
#
#   --server      full server setup (setup-server, as root through sudo) instead
#                 of only the CLI tools and dotfiles (install-dotfiles)
#   --branch REF  use this branch for both the scripts and the dotfiles
#   --help        show this help; with --server, the server options
#
# Every other option is passed on, e.g. --no-nvim or --no-docker.
# DOTFILES_REPO=you/your-fork installs from a fork instead.

set -euo pipefail

# Everything is in main(), called on the last line, so that an interrupted
# download runs nothing.
main() {
  local repo="${DOTFILES_REPO:-domokost/chezmoi}" ref=main server=0 help=0 args=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --server) server=1 ;;
      --branch) ref="${2:?--branch needs a value}"; args+=("$1" "$2"); shift ;;
      -h|--help) help=1; args+=(--help) ;;
      *) args+=("$1") ;;
    esac
    shift
  done

  if [ "$help" -eq 1 ] && [ "$server" -eq 0 ]; then
    cat <<'USAGE'
usage: install.sh [--server] [--branch REF] [options]

  (default)     CLI tools and dotfiles for the current user
                options: --no-chsh --no-nvim --no-system --force --agent-tools
  --server      full Debian/Ubuntu server setup, through sudo
                options: see install.sh --server --help
USAGE
    return
  fi

  command -v curl >/dev/null || { echo "error: curl is required" >&2; exit 1; }
  local name=install-dotfiles
  [ "$server" -eq 0 ] || name=setup-server
  script="$(mktemp)"
  trap 'rm -f "$script"' EXIT
  curl -fsSL "https://raw.githubusercontent.com/$repo/$ref/dot_local/bin/executable_$name" -o "$script"

  local cmd=(env "DOTFILES_REPO=$repo" bash "$script" ${args[@]+"${args[@]}"})
  if [ "$server" -eq 1 ] && [ "$help" -eq 0 ] && [ "$(id -u)" -ne 0 ]; then
    command -v sudo >/dev/null || { echo "error: --server needs root or sudo" >&2; exit 1; }
    cmd=(sudo "${cmd[@]}")
  fi

  # Under `curl | bash` stdin is this script: give prompts the terminal instead
  if [ ! -t 0 ] && { : </dev/tty; } 2>/dev/null; then
    "${cmd[@]}" </dev/tty
  else
    "${cmd[@]}" </dev/null
  fi
}

main "$@"
