# dotfiles

My shell, tmux and Neovim setup, managed with [chezmoi](https://www.chezmoi.io/).
Works on Debian/Ubuntu and on Arch-based systems, including Omarchy.

## Install

Run as your normal user:

```sh
curl -fsSL https://raw.githubusercontent.com/domokost/chezmoi/main/install.sh | bash
```

This installs the CLI tools (neovim, tmux, fzf, zoxide, eza, bat, starship, ...),
applies the dotfiles, sets up the zsh and Neovim plugins, and makes zsh the login
shell. Files it would overwrite are first copied to
`~/.local/state/dotfiles-backup/`. Re-run it any time with `install-dotfiles`.

> `dot_gitconfig` contains my name and email. If you are not me, fork the repo,
> change that file, and install with
> `curl -fsSL https://raw.githubusercontent.com/YOU/chezmoi/main/install.sh | DOTFILES_REPO=YOU/chezmoi bash`.
> Replace `.sops.yaml` and `secrets/` with your own too; without my key they are skipped.

To pass options, add them after `bash -s --`:

| Option | Effect |
|---|---|
| `--no-chsh` | keep the current login shell |
| `--no-nvim` | don't install the Neovim plugins |
| `--no-system` | skip everything that needs sudo |
| `--force` | overwrite locally changed files without asking |
| `--agent-tools` | also install the [agent tools](#agent-tools) |
| `--branch REF` | install from another branch |

## Servers

For a full Debian/Ubuntu server setup:

```sh
curl -fsSL https://raw.githubusercontent.com/domokost/chezmoi/main/install.sh | bash -s -- --server
```

On top of the dotfiles this installs build, debug and network tools, GitHub CLI,
Docker, Rust, Claude Code and opencode, and turns on unattended upgrades. Skip
parts with `--no-docker`, `--no-rust`, `--no-claude`, `--no-opencode` or
`--no-nvim`, or add `--agent-tools`; `--server --help` lists everything. As root without sudo, add
`--user NAME`. Afterwards: `sudo ~/.local/bin/setup-server`.

## Secrets

Environment variables such as API keys are in `secrets/env.sops.yaml`, encrypted
with [sops](https://getsops.io/) and [age](https://age-encryption.org/). They are
decrypted to `~/.config/secrets/env.sh` when the dotfiles are applied. Machines
without the key skip this step.

```sh
dotfiles-secrets edit      # edit, re-encrypt and apply
dotfiles-secrets status    # list variable names, without values
dotfiles-secrets edit ssh  # the same for the SSH hosts
```

SSH host entries are in `secrets/ssh.sops.yaml` and go to `~/.ssh/config.d/tar`.
`~/.ssh/config` only gets an `Include` line; its other contents are kept. Private
SSH keys are not in this repo: create one on each machine.

Where `~/.ssh/domokos-tar-io-27` and its `.pub` exist, `chezmoi apply` (and `update`)
links `~/.ssh/id_ed25519` and `id_ed25519.pub` to them. Existing files are kept as
`id_ed25519.backup-<time>` and `id_ed25519.backup-<time>.pub`.

To enable secrets on another machine, copy the key there and apply:

```sh
ssh HOST 'mkdir -p -m 700 ~/.config/sops/age'
scp -p ~/.config/sops/age/keys.txt HOST:.config/sops/age/
ssh -t HOST 'zsh -lc "chezmoi apply"'
```

The key can't be recovered if it is lost, so keep a copy in a password manager. If no
other machine is at hand, copy the whole key file from there (mine is in Bitwarden):

```sh
mkdir -p -m 700 ~/.config/sops/age
(umask 077 && cat > ~/.config/sops/age/keys.txt)   # paste, Enter, then Ctrl-D
age-keygen -y ~/.config/sops/age/keys.txt          # must match the key in .sops.yaml
chezmoi apply
```

## Commit signing

Commits are signed with SSH on machines that have a signing key; others skip it.
Each machine has its own key, which is never stored in this repo:

```sh
ssh-keygen -t ed25519 -f ~/.ssh/github-signing-27 -C "you@example.com signing $(hostname)"
chezmoi apply ~/.gitconfig ~/.config/git
```

Add the `.pub` file to GitHub as a **signing key**, and to
`dot_config/git/allowed_signers` so that `git log --show-signature` accepts it.

## Agent tools

An optional toolset for coding agents such as Claude Code, about 1 GB plus a
browser, for Debian/Ubuntu and Omarchy: Chromium with the Playwright MCP server, a Python with
data, office and PDF packages (`hcpy`), linters, database clients, and the Azure
and Cloudflare CLIs. It also installs my global [`CLAUDE.md`](.chezmoitemplates/agent-instructions.md),
which tells agents what is there, and my Claude Code settings and status line. The selection started from
[HolyClaude](https://github.com/CoderLuii/HolyClaude).

The settings in [`claude-settings.json`](.chezmoitemplates/claude-settings.json)
are merged into `~/.claude/settings.json`, so other settings on a machine are kept.
They include `"defaultMode": "auto"`, which lets Claude Code run most commands
without asking.

```sh
sudo ~/.local/bin/agent-tools system-deps   # once: browser libraries, fonts, ffmpeg
agent-tools install                         # install or update
agent-tools doctor                          # run every tool
agent-tools uninstall
```

On Omarchy the packages come from pacman instead of Homebrew, and `install` adds any
that are missing, so `system-deps` is not needed first. Omarchy's own Chromium, pi, pnpm
and tsc are used, the instructions go to `~/.agents/AGENTS.md` (which Omarchy links into
every agent), and Claude Code also gets the TypeScript and Python language server plugins.

To update the pinned versions, in `agent-tools/`:

```sh
npm install --package-lock-only --ignore-scripts    # after editing package.json
uv pip compile --upgrade --python-version 3.13 --generate-hashes requirements.in -o requirements.lock
uv pip compile --upgrade --python-version 3.13 --generate-hashes --prerelease=allow azure.in -o azure.lock
```

Keep `playwright` at the same version in `package.json` and `requirements.in`.

## Key list

`prefix ?` in tmux, or `Alt+/` at a zsh prompt, opens a floating window with all
tmux and zsh keys. Type to search, Enter runs the selected key, Esc closes it.
Give new tmux bindings a description with `bind -N "text" KEY ...`; descriptions
for zsh widgets are in `~/.config/zsh/keys.zsh`.

## Omarchy

Omarchy uses the same shell, prompt, tmux, Neovim and git setup as the other
machines. On top of that come its desktop settings (Hyprland, bar, Tar Dark theme),
and Neovim follows the active Omarchy theme. Bash stays
the login shell and starts zsh in interactive terminals; to turn that off, run
`touch ~/.config/no-zsh`.

## License

[MIT](LICENSE). `dot_config/nvim/` is based on the LazyVim starter and keeps its
[Apache 2.0 license](dot_config/nvim/LICENSE).
