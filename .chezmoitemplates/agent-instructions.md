{{- $omarchy := eq (dig "osRelease" "id" "" .chezmoi) "omarchy" -}}
# Tools on this machine

{{ if $omarchy }}Omarchy (Arch Linux, Hyprland). For anything about the desktop, installing software or root commands, follow the `omarchy` skill; install packages from the Omarchy/Arch repos, never Homebrew. These tools are installed by `agent-tools`, from the chezmoi dotfiles repo. This file is managed there too: edit `.chezmoitemplates/agent-instructions.md` in that repo, never `~/.agents/AGENTS.md` or the links Omarchy makes to it (the repo is public).{{ else }}Ubuntu, no passwordless `sudo`: ask the user to run root commands. These tools are installed by `agent-tools`, from the chezmoi dotfiles repo. This file is managed there too: edit `.chezmoitemplates/agent-instructions.md` in that repo, never the copy in `~/.claude` (the repo is public).{{ end }} If a tool misbehaves, run `agent-tools doctor`.

**A project's own tools come first** (`node_modules/.bin`, its venv, its lockfile's package manager). Use the global ones below for one-off work or when the project has none.

## Which tool for what

| Task | Use |
|---|---|
| Find text / files | `rg PATTERN`, `fd NAME` |
{{ if $omarchy }}| Find or rewrite code by structure | `ast-grep run -p PATTERN -l LANG` |
{{ end }}| Read or edit JSON / YAML | `jq`, `yq` (Mike Farah's syntax) |
| One-off Python script | `hcpy script.py` |
| Python needing another package | `uv run --no-project --with PKG python script.py` |
| Run a TypeScript file | `tsx file.ts` |
| Look at or click through a web page | `playwright` MCP tools |
| Scripted or repeated screenshots | `hcpy` with `playwright` |
| Convert documents | `pandoc in.md -o out.docx` |
| Markdown or HTML to PDF | `pandoc in.md -s -o out.html`, then `hcpy -m weasyprint out.html out.pdf` |
| Images / audio and video | `magick`, `ffmpeg` |
| Databases | `psql`, `pg_dump`, `sqlite3`, `redis-cli` |
| GitHub | `gh` |
| Long-running process that must outlive the session | `tmux new -d -s NAME 'COMMAND'` |

## Python

`hcpy` is a separate Python 3.13; system `python3` has none of these packages.

- Data: pandas, numpy, matplotlib, seaborn
- Office: openpyxl, xlsxwriter, xlrd, python-docx, python-pptx
- PDF and images: weasyprint, reportlab, fpdf2, pymupdf, img2pdf, cairosvg, pillow
- Web: requests, httpx, aiohttp, beautifulsoup4, lxml, fastapi, uvicorn, playwright
- Tests: pytest, pytest-asyncio (`hcpy -m pytest`)

Don't install into it: `agent-tools install` removes anything not in its lockfile. Projects get their own environment through `uv`.

## Browser

After a UI change, open the page, look at a screenshot and check the console for errors before calling it done.

- **Interactive:** the `playwright` MCP tools (Claude Code only). They run headless with a fresh profile, so there are no saved logins.
- **One screenshot:** `chromium --headless --screenshot=/abs/out.png --window-size=1280,800 URL`
- **Script:** {{ if $omarchy }}`p.chromium.launch(executable_path="/usr/bin/chromium")`{{ else }}`p.chromium.launch()`{{ end }} from `playwright.sync_api`, run with `hcpy`. Wait for the content you need before the screenshot; animated pages can otherwise come out blank.
{{ if $omarchy }}- **Sites that need a login, or desktop apps:** the `omarchy-browser` and `omarchy-computer` skills.
{{ end }}- **Audit:** `CHROME_PATH={{ if $omarchy }}/usr/bin/chromium{{ else }}~/.local/bin/chromium{{ end }} lighthouse URL --chrome-flags=--headless --output=json --output-path=/abs/report.json`

## Code quality

- Shell: `shellcheck`{{ if $omarchy }}, `shfmt -d`{{ end }}. Run it on every shell script you write or change.
- JS/TS: `eslint`, `prettier`, `tsc --noEmit`, using the project's config. Don't reformat files you weren't asked to touch.
- Python: {{ if $omarchy }}`ruff check`, `pyright`{{ else }}`flake8`{{ end }}, and `bandit -r PATH` for security issues.
- `desloppify scan --path .`, then `desloppify next`: a whole-codebase quality scan. It writes `.desloppify/` into the project, so run it only when asked.

## Cloud

- **Azure:** `az`. Check the login and subscription with `az account show`.
- **Cloudflare:** `wrangler`. Check the login with `wrangler whoami`; `wrangler dev` runs a Worker locally.
- If not signed in, ask the user to run `az login` or `wrangler login`.
- Reading is fine. Ask before anything that creates, changes, deploys or deletes resources, and name the account and resource when you ask.

## Other coding agents

Use these only when the user asks, for example for a second opinion. They send code to their own model provider.

- `opencode run "PROMPT"`
- `pi -p "PROMPT"` (needs a provider first: run `pi`, then `/login`)

## Memory

All agents share one memory in `~/workspace/agent-memory`; skip this section on machines without that folder. If `MEMORY.md` from there is not already in your context, read it at the start of a task, then open only the files relevant to the current project.

- **Save** facts a later session needs and can't get from the code, git history or project docs: user preferences and corrections, decisions with their reason, external gotchas.
- **Where:** `<project>/<slug>.md`, using the project's folder name in `~/workspace`, or `global/<slug>.md` if it applies everywhere. One fact per file, with `name`, `description` and `metadata.type` (`user`, `feedback`, `project` or `reference`) in the frontmatter.
- **Index:** add one line to `MEMORY.md` under the project's heading.
- Update an existing memory rather than adding a duplicate, and delete ones that are wrong. Memories can be out of date: check before relying on them.
- Never save passwords, tokens, keys, or personal details from `obsidian/` or email.
- After saving, run `~/workspace/agent-memory/sync.sh`.
