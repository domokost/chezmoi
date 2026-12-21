# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A [chezmoi](https://www.chezmoi.io/) source directory for personal dotfiles (Debian/Ubuntu + Homebrew on Linux; also Omarchy/Arch via pacman). There is no build, lint, or test suite. Files here are templates for `$HOME`, using chezmoi's naming: `dot_foo` → `~/.foo`, `executable_` prefix → mode +x, `dot_config/...` → `~/.config/...`. Edit the source files here, never the applied copies in `$HOME`.

## Commands

- `chezmoi diff` / `chezmoi apply` — preview / apply source changes to `$HOME`
- `chezmoi apply --dry-run --verbose` — safe check of what would change
- `bash dot_local/bin/executable_install-dotfiles [--no-chsh] [--no-nvim]` — bootstrap script (idempotent); installed as `~/.local/bin/install-dotfiles`. Installs apt prereqs, Homebrew (`/home/linuxbrew/.linuxbrew`), brew packages (list in `BREW_PACKAGES`), applies dotfiles, bootstraps zinit and LazyVim. Keep `BREW_PACKAGES` in sync with tools the shell configs call (fzf, zoxide, eza, bat, starship, ...).
- `bash -n dot_local/bin/executable_install-dotfiles` — syntax-check the script after editing
- `sudo setup-server [--user NAME] [--branch REF] [--auto-reboot] [--no-docker|--no-rust|--no-claude|--no-opencode|--no-nvim]` (`dot_local/bin/executable_setup-server`) — unattended root-level server setup for Debian/Ubuntu: dev tools (apt list mirrors the `code` server), GitHub CLI + Docker from official repos, unattended-upgrades (security + -updates; no third-party repos so Docker isn't restarted), zsh login shell, a user-owned `/home/linuxbrew`, then runs `install-dotfiles --no-system --force` as the user (downloaded from `--branch`; `INSTALL_DOTFILES=path` uses a local copy for testing), rustup, Claude Code and opencode. `install-dotfiles` always backs up files it would overwrite to `~/.local/state/dotfiles-backup/`.

## Architecture

- **Shell**: `dot_zshenv` sets PATH/locale and a static Homebrew env (`/home/linuxbrew/.linuxbrew`) so non-login shells and scripts get brew. `dot_zshrc` bootstraps zinit itself (clones on first start); order matters: zsh-completions → cached `compinit` → fzf-tab → turbo-loaded autosuggestions/syntax-highlighting, then starship, fzf, zoxide. History lives in `~/.local/state/zsh/history`. The last block attaches to a running tmux session (`main`, else the most recent; creates `main` if there is none) only for real interactive TTYs (skipped in VS Code/non-tty shells, and inside `TERM=tmux*` unless over ssh, so `install-dotfiles` bootstrap isn't affected). `dot_aliases` is sourced by both zsh and bash (`dot_bashrc`). AI agent shells (`CLAUDECODE`/`OPENCODE`/`AI_AGENT` set, but not opencode's human terminal `OPENCODE_TERMINAL`) `return` from `.zshrc` right after history/Omarchy env, so Claude Code's shell snapshot never captures the zoxide `cd`, eza/bat aliases, plugins, prompt or tmux attach; keep new interactive-only additions below that guard.
- **tmux / terminal for TUIs**: `tmux.conf` advertises truecolor, undercurl, OSC 8, OSC 52, extended keys (CSI-u, for Shift+Enter in Claude Code/opencode), synchronized output and passthrough (OSC 9/777 notifications). Bells in background windows show in the status bar.
- **tmux**: `dot_config/tmux/tmux.conf` uses TPM, but plugins are NOT vendored: `.chezmoiexternal.toml` makes chezmoi clone them into `~/.config/tmux/plugins/`. The status bar/theme is hand-written in `tmux.conf` (no theme plugin); plugins load via the final `run tpm`.
- **Nested tmux (ssh)**: over ssh the remote `.zshrc` attaches to its own `main`, even from inside a local tmux. It first sets the pane title to `tmux-nested`; the local `pane-title-changed` hook then moves the local bar to the bottom, dims it (`@remote`) and passes all keys through. The `ssh` wrapper in `.zshrc` undoes this; F12 switches by hand. The commands are stored in `@nested_*`/`@keys_*` options, not `command-alias` (aliases cannot be used in the file that defines them). Theme formats come in `@*_on`/`@*_off` pairs.
- **Persistence**: tmux-resurrect/continuum are cloned everywhere but loaded only on servers (not WSL or Omarchy).
- **Git**: `dot_gitconfig` holds the identity, default branch and the gh credential helper for every machine; `git config --global` edits must be copied back here (`chezmoi add ~/.gitconfig`).
- **Theme**: everything uses the Hackerman (omarchy) palette with a darker background (`#05060b`, base of `#0B0C16`): hand-coded in `tmux.conf`, `starship.toml` (`[palettes.hackerman]`), `.zshrc` (LS/EZA/FZF colours, fast-syntax-highlighting), `.vimrc` (highlight overrides), and nvim (catppuccin `color_overrides` in `lua/plugins/colorscheme.lua`). Keep hex values consistent across these files; the terminal emulator's own ANSI palette is outside this repo.
- `.chezmoiignore` keeps `README.md`/`CLAUDE.md` out of `$HOME`.
- **Neovim**: `dot_config/nvim/` is a LazyVim starter config. Custom changes live in `lua/config/` (options, keymaps, autocmds) and `lua/plugins/` (one spec file per plugin tweak); `lazy-lock.json` pins plugin versions. Lua is formatted per `stylua.toml`.
- **Prompt**: `dot_config/starship.toml`; also `dot_vimrc`.

## Omarchy / Arch

- `.chezmoiignore` and `dot_bashrc.tmpl` branch on `.chezmoi.osRelease.id`. On `omarchy` the repo does NOT manage `.config/nvim`, `starship.toml` or tmux plugins; `tmux.conf` is managed there too, with the same hand-written theme (plus a `C-s` second prefix) (Omarchy's nvim theme stays), and `~/.bashrc` keeps the Omarchy bootstrap block.
- Bash stays the login shell on Omarchy; `~/.bashrc` ends with a guarded `exec zsh` (opt out: `touch ~/.config/no-zsh` or `NO_ZSH=1`). `dot_config/zsh/omarchy.zsh` (Omarchy only) ports the env vars, `mise activate zsh` and aliases that zsh does not inherit from `$OMARCHY_PATH/default/bash/*`.
- `.zshrc` skips the tmux auto-attach when `/usr/share/omarchy` exists.
- `install-dotfiles` uses pacman instead of apt+Homebrew when `apt-get` is absent and `pacman` is present, and does not chsh on Omarchy.
- Keep Debian/Ubuntu working: any Omarchy-only logic must be gated on the os id or on `/usr/share/omarchy`.
