# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A [chezmoi](https://www.chezmoi.io/) source directory for personal dotfiles (Debian/Ubuntu + Homebrew on Linux). There is no build, lint, or test suite. Files here are templates for `$HOME`, using chezmoi's naming: `dot_foo` → `~/.foo`, `executable_` prefix → mode +x, `dot_config/...` → `~/.config/...`. Edit the source files here, never the applied copies in `$HOME`.

## Commands

- `chezmoi diff` / `chezmoi apply` — preview / apply source changes to `$HOME`
- `chezmoi apply --dry-run --verbose` — safe check of what would change
- `bash dot_local/bin/executable_install-dotfiles [--no-chsh] [--no-nvim]` — bootstrap script (idempotent); installed as `~/.local/bin/install-dotfiles`. Installs apt prereqs, Homebrew (`/home/linuxbrew/.linuxbrew`), brew packages (list in `BREW_PACKAGES`), applies dotfiles, bootstraps zinit and LazyVim. Keep `BREW_PACKAGES` in sync with tools the shell configs call (fzf, zoxide, eza, bat, starship, ...).
- `bash -n dot_local/bin/executable_install-dotfiles` — syntax-check the script after editing

## Architecture

- **Shell**: `dot_zshenv` sets PATH/locale and a static Homebrew env (`/home/linuxbrew/.linuxbrew`) so non-login shells and scripts get brew. `dot_zshrc` bootstraps zinit itself (clones on first start); order matters: zsh-completions → cached `compinit` → fzf-tab → turbo-loaded autosuggestions/syntax-highlighting, then starship, fzf, zoxide. History lives in `~/.local/state/zsh/history`. The last block attaches to tmux session `main` only for real interactive TTYs (skipped in VS Code/non-tty shells, so `install-dotfiles` bootstrap isn't affected). `dot_aliases` is sourced by both zsh and bash (`dot_bashrc`).
- **tmux**: `dot_config/tmux/tmux.conf` uses TPM, but plugins are NOT vendored: `.chezmoiexternal.toml` makes chezmoi clone them into `~/.config/tmux/plugins/`. Catppuccin is loaded directly (`run .../tmux/catppuccin.tmux`) before `status-right` is set, because its module variables must exist first; the other plugins load via the final `run tpm`.
- `.chezmoiignore` keeps `README.md`/`CLAUDE.md` out of `$HOME`.
- **Neovim**: `dot_config/nvim/` is a LazyVim starter config. Custom changes live in `lua/config/` (options, keymaps, autocmds) and `lua/plugins/` (one spec file per plugin tweak); `lazy-lock.json` pins plugin versions. Lua is formatted per `stylua.toml`.
- **Prompt**: `dot_config/starship.toml`; also `dot_vimrc`.
