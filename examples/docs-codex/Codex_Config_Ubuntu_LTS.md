# OpenAI Codex `.codex` Configuration Guide (Ubuntu LTS)

## 1) Conceptual map

* **What Codex is.** A coding agent you can run locally (CLI), inside your IDE (VS Code-based extension), or as a **cloud** agent. ([OpenAI Developers][1])
* **Where it runs.**

  * **CLI**: local terminal. Supports non-interactive runs with `codex exec`. \[official] ([OpenAI Developers][1])
  * **IDE extension**: VS Code, Cursor, Windsurf. Can hand off tasks to **cloud** and back. \[official] ([OpenAI Developers][2])
  * **Cloud**: runs in OpenAI’s sandbox with repo access. \[official] ([OpenAI Developers][3])
* **Where Codex reads config/guidance.**

  * **User config**: `~/.codex/config.toml` (MCP and other prefs). \[official] ([GitHub][4])
  * **Project guidance**: `AGENTS.md` (agent rules) in your repo. \[official]&#x20;

---

## 2) User-scoped vs project-scoped

* **User-scoped `~/.codex/`**: **supported** now. Use it for models, approvals, MCP servers, and personal guidance. \[official] ([GitHub][4])
* **Project-scoped `./.codex/`**: **requested / limited**. Several issues request per-repo config; not guaranteed across builds. Safest pattern: keep config in `~/.codex/` and **project guidance** in `AGENTS.md` at repo root. \[repo issue] ([GitHub][5])
* **How `AGENTS.md` scopes**: Put `AGENTS.md` at repo root to apply rules to the **whole tree**; use subfolder `AGENTS.md` for narrower scope. Standard is defined in **agents.md** spec; Codex supports treating files as `AGENTS.md`. \[official + repo issue]&#x20;

---

## 3) `~/.codex/config.toml` best practices

### Minimal starter

```toml
# ~/.codex/config.toml
model = "gpt-5-codex"
model_reasoning_effort = "medium"  # low | medium | high
approval_policy = "on-request"      # choose: untrusted | on-failure | on-request | never
```

CLI 0.39 renames approval modes (auto -> on-failure, ask -> on-request); update legacy configs before running.

### Add an MCP server (stdio)  \[official]

```toml
# ~/.codex/config.toml
[mcp_servers.context7]
command = "npx"
args = ["-y", "@upstash/context7-mcp"]
env = { UPSTASH_REDIS_REST_URL = "<url>", UPSTASH_REDIS_REST_TOKEN = "<token>" }
startup_timeout_ms = 30000
```

Codex enables MCP by defining `mcp_servers` in `~/.codex/config.toml`. \[official] ([GitHub][4])
Notes and version gaps: stdio is the supported transport today; SSE/remote MCPs are requested and may fail in some versions. \[repo issue] ([GitHub][6])

### Version quirks: `config.toml` vs `config.json`

* Default docs point to `~/.codex/config.toml`. \[official] ([GitHub][4])
* Some builds create or honor `~/.codex/config.json`. Verify **which file your binary reads** using `/status` in the UI and by overriding with `-c key=value` to confirm effective settings. \[community/repo issues] ([GitHub][7])

### Security and portability

* Keep secrets in env vars sourced by `env = { ... }` under `mcp_servers`. Do **not** commit secrets to `AGENTS.md`. \[official] ([OpenAI Developers][1])
* Use the `on-failure` policy carefully; prefer repo-root workspaces and VCS to review diffs. \[official] ([OpenAI Developers][1])

---

## 4) Reusable prompts and templates

### Slash-command prompts from `~/.codex/prompts/`  \[community]

Create `.md` files here to register lightweight slash commands (feature is rolling out and version-dependent).

```bash
mkdir -p ~/.codex/prompts
```

* `~/.codex/prompts/review.md`

```markdown
# /review
Run linters and summarize risks. Ask before mutating files. Output: checklist + diffs.
```

* `~/.codex/prompts/tests.md`

```markdown
# /tests
Identify missing tests. Generate table of cases, then create minimal tests. Ask before writes.
```

Invoke: type `/review` or `/tests` in Codex. \[community]

### Parameterized patterns  \[community]

Use placeholders like `<module>` or `<risk-level>` inside the prompt and fill at runtime in your message.

### Templates location

`~/.codex/templates/` is a **community convention** for larger snippets referenced from prompts; not an official path. Link by pasting file content or referencing in your prompt. \[community]

---

## 5) Legacy instructions

* Older builds mentioned `~/.codex/instructions.md` and `CODEX.md`. Current portable mechanism is **`AGENTS.md`**. Migrate content into `AGENTS.md`. \[repo issues + official spec] ([GitHub][9])

**Migration snippet**

```bash
# move legacy to agents
cp ~/.codex/instructions.md ~/.codex/AGENTS.md  # personal baseline
cp CODEX.md AGENTS.md                           # project file
```

---

## 6) IDE extension vs Terminal (CLI)

| Capability                          | CLI         | IDE                            | Cloud |
| ----------------------------------- | ----------- | ------------------------------ | ----- |
| Local edits, run cmds               | Yes         | Yes                            | N/A   |
| Non-interactive runs (`codex exec`) | Yes         | —                              | —     |
| Delegate to cloud                   | —           | Yes                            | Yes   |
| Windows                             | Use **WSL** | Experimental; best via **WSL** | N/A   |

* **CLI**: `codex exec "fix the CI failure"` for CI or one-shot tasks. \[official] ([OpenAI Developers][1])
* **IDE**: Best for day-to-day coding, with “Run in the cloud” for heavy jobs and return results to local. \[official] ([OpenAI Developers][2])
* **Windows**: OpenAI recommends **WSL** for both CLI and IDE. \[official] ([OpenAI Developers][1])
* **Approval modes**: Align config with the IDE/CLI approval model; review outside-workspace or network requests. \[official] ([OpenAI Developers][1])
* **Limits**: A `/resume` command is requested but not guaranteed across versions. \[repo issue] ([GitHub][10])

---

## 7) Hands-on examples

### Clean layout

```bash
~/.codex/
├─ config.toml
├─ AGENTS.md                # personal rules (optional)
├─ prompts/
│  ├─ review.md
│  └─ tests.md
└─ templates/               # community convention
```

### Sample `config.toml` with one MCP

```toml
model = "gpt-5-codex"
approval_policy = "on-request"

[mcp_servers.context7]
command = "npx"
args = ["-y", "@upstash/context7-mcp"]
env = { UPSTASH_REDIS_REST_URL = "...", UPSTASH_REDIS_REST_TOKEN = "..." }
startup_timeout_ms = 30000
```

\[official + repo] ([GitHub][4])

### Example `AGENTS.md` (repo root)

```markdown
# Build & Test
- Build: `npm ci && npm run build`
- Test:  `npm test -- --reporter=dot`

# Style
- Use Prettier defaults. No wildcard imports.

# PR message
- Title: feat(scope): short summary
- Body: What changed, why, tests added, risks.
```

\[official spec]&#x20;

### Invoke prompts

* In CLI/IDE: type `/review` or `/tests`. \[community]

### Useful one-liners

```bash
# Run Codex on a repo
codex

# One-shot CI task
codex exec "fix the CI failure"    # non-interactive

# Prefer WSL on Windows (inside WSL)
codex
```

\[official] ([OpenAI Developers][1])

---

## 8) Pitfalls & troubleshooting

* **Which config is loaded?**

  * Use `/status` to inspect active settings and workspace. \[official] ([OpenAI Developers][11])
  * Force-override with `-c key=value` to validate (e.g., `-c model="gpt-5-codex"`). \[repo issue] ([GitHub][7])
* **`config.json` vs `config.toml`**: Some builds write/read JSON; prefer TOML per docs, but check effective file as above. \[community] ([Reddit][12])
* **MCP doesn’t start**: Most builds support **stdio** servers; SSE/remote servers may fail. Verify `command/args` on PATH; raise timeouts. \[repo issue] ([GitHub][6])
* **Windows**: If MCP processes fail, switch to **WSL**. \[official + repo issue] ([OpenAI Developers][2])
* **Project-scoped config**: `./.codex` is not reliable today; keep user config in `~/.codex/`. \[repo issue] ([GitHub][5])

---

## 9) Checklist — from zero to productive

1. Install: `npm i -g @openai/codex` or `brew install codex`. \[official] ([OpenAI Developers][1])
2. Linux/WSL: prefer Ubuntu LTS or WSL on Windows. \[official] ([OpenAI Developers][1])
3. Create `~/.codex/config.toml` with model + approvals. \[official] ([GitHub][4])
4. Add MCP servers under `[mcp_servers.*]` if needed. \[official] ([GitHub][4])
5. Put repo rules in `AGENTS.md` at repo root. \[official]&#x20;
6. Optionally add `~/.codex/AGENTS.md` for personal rules. \[repo issue] ([GitHub][13])
7. (Community) Add `~/.codex/prompts/*.md` for slash-prompts. \[community]
8. Start: `codex` in repo; check `/status`. \[official] ([OpenAI Developers][11])
9. CI: `codex exec "run tests"` in your pipeline. \[official] ([OpenAI Developers][1])
10. Windows: run inside **WSL** for best results. \[official] ([OpenAI Developers][1])

---

## Appendix: References

* **CLI** overview, `codex exec`, approvals, WSL note. \[official] ([OpenAI Developers][1])
* **IDE** setup and WSL guidance. \[official] ([OpenAI Developers][2])
* **IDE → Cloud tasks** handoff. \[official] ([OpenAI Developers][14])
* **Config path & MCP** (`~/.codex/config.toml`, `mcp_servers`). \[official] ([GitHub][4])
* **AGENTS.md** spec. \[official]&#x20;
* **Prompts folder & legacy instructions**. \[community/repo issues]
* **Project-scoped config requests**. \[repo issues] ([GitHub][5])

---

## Quickstart

```bash
# 1) Install
npm i -g @openai/codex

# 2) Configure (Ubuntu LTS)
mkdir -p ~/.codex
cat > ~/.codex/config.toml <<'TOML'
model = "gpt-5-codex"
approval_policy = "on-request"
[mcp_servers.context7]
command = "npx"
args = ["-y", "@upstash/context7-mcp"]
env = { UPSTASH_REDIS_REST_URL = "...", UPSTASH_REDIS_REST_TOKEN = "..." }
TOML

# 3) Add repo guidance
cat > AGENTS.md <<'MD'
- Build: npm ci && npm run build
- Test:  npm test -- --reporter=dot
- Style: Prettier defaults; no wildcard imports.
MD

# 4) Run locally; check status
codex           # then type /status, /approvals, /model

# 5) CI one-liner
codex exec "run tests and summarize failures"
```

\[official] ([OpenAI Developers][1])

**Tagging rule:** keep **\[official]** as your baseline; use **\[community]/\[repo issue]** features behind version checks.

[1]: https://developers.openai.com/codex/cli "Codex CLI"
[2]: https://developers.openai.com/codex/ide "Codex IDE extension"
[3]: https://developers.openai.com/codex/cloud/?utm_source=chatgpt.com "Codex cloud"
[4]: https://github.com/openai/codex?utm_source=chatgpt.com "openai/codex: Lightweight coding agent that runs in your ..."
[5]: https://github.com/openai/codex/issues/430 "allow config per repo · Issue #430 · openai/codex · GitHub"
[6]: https://github.com/openai/codex/issues/2129?utm_source=chatgpt.com "Native SSE transport support for MCP servers · Issue #2129"
[7]: https://github.com/openai/codex/issues/3447?utm_source=chatgpt.com "Documentation for `codex proto` missing · Issue #3447"
[9]: https://github.com/openai/codex/issues/1132?utm_source=chatgpt.com "Documentation inconsistency: README.md vs. Prompting ..."
[10]: https://github.com/openai/codex/issues/1991?utm_source=chatgpt.com "[Feature Request] Add /resume command to continue after ... - GitHub"
[11]: https://developers.openai.com/codex/security/?utm_source=chatgpt.com "Codex security guide"
[12]: https://www.reddit.com/r/OpenAI/comments/1n548tz/confusing_configs_of_codex_cli/?utm_source=chatgpt.com "Confusing configs of Codex CLI : r/OpenAI"
[13]: https://github.com/openai/codex/issues/960?utm_source=chatgpt.com "readme points to wrong file for personal global guidance"
[14]: https://developers.openai.com/codex/ide/cloud-tasks "Codex IDE → Cloud tasks"
