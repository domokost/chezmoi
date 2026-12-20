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

## Servers

On a Debian/Ubuntu server, run once (and re-run any time) from your account.
The repo is private, so copy the script over and give it GitHub access (an
existing `gh auth login` on the server, or a token):

```sh
scp dot_local/bin/executable_setup-server HOST:setup-server
ssh -t HOST 'sudo GH_TOKEN=<token> bash setup-server'   # or without GH_TOKEN if gh is logged in
```

It installs the developer toolset (build/debug/network tools, GitHub CLI,
Docker, Rust, Claude Code, opencode), enables unattended security/stable
upgrades, and applies these dotfiles for you. `--help` lists the options
(`--auto-reboot`, `--no-docker`, ...). Afterwards: `sudo ~/.local/bin/setup-server`.

## Omarchy / Arch

`install-dotfiles` also works on Arch-based systems (pacman, no Homebrew). On
Omarchy the theme-related files (nvim, tmux.conf, starship.toml) are left to
Omarchy, bash remains the login shell and starts zsh interactively
(`touch ~/.config/no-zsh` to opt out).
