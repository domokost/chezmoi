# chezmoi

## Install

On a fresh Debian/Ubuntu machine:

```sh
curl -fsSL https://raw.githubusercontent.com/domokost/chezmoi/main/dot_local/bin/executable_install-dotfiles | bash
```

This installs apt prerequisites, Homebrew, the CLI tools the config uses
(neovim, tmux, fzf, zoxide, eza, bat, dust, duf, starship, ...), applies the
dotfiles with chezmoi, bootstraps zinit and LazyVim, and switches the login
shell to zsh. Once applied it is available as `~/.local/bin/install-dotfiles`
(`--no-chsh`, `--no-nvim` to skip steps).

## Omarchy / Arch

`install-dotfiles` also works on Arch-based systems (pacman, no Homebrew). On
Omarchy the theme-related files (nvim, tmux.conf, starship.toml) are left to
Omarchy, bash remains the login shell and starts zsh interactively
(`touch ~/.config/no-zsh` to opt out).
