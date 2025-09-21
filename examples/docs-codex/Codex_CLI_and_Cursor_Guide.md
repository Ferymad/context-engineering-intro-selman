# Codex CLI & Cursor Extension Guide (v0.39.0)

**Scope**: Opinionated, practical reference for running the Codex CLI 0.39.0 locally, pairing it with the Cursor IDE extension, and sharing guidance with AGENTS.md. Assumes Ubuntu LTS (or WSL) and a Git-based workflow.

---

## 1. How Codex Fits Together

| Surface | Runs Where | Ideal Use | Notes |
| --- | --- | --- | --- |
| Codex CLI | Local shell | Hands-on edits, scripting, CI | Provides `codex` REPL and `codex exec` for non-interactive runs.[^cli] |
| Cursor extension | VS Code-compatible IDE | Structured conversations, inline diffs | Can hand off tasks to Codex Cloud and then pull results back locally.[^ide] |
| Codex Cloud | OpenAI sandbox | Heavy compute, long jobs | Triggered from Cursor or the web UI; cannot read local-only files. |

Key ideas:
- Codex checks for project instructions in `AGENTS.md` files starting at the workspace root and then walking down folders.[^agents]
- User-level preferences, including MCP servers, live in `~/.codex/` alongside optional personal `AGENTS.md` and prompt templates.[^config]
- Version 0.39.0 defaults to the `gpt-5-codex` model and supports reasoning effort flags (`low`, `medium`, `high`).[^release]

---

## 2. Install & Update

### 2.1 Codex CLI
- `npm install -g @openai/codex` or `brew install codex` (macOS).[^cli]
- Verify: `codex --version` → expect `0.39.0`.
- CLI looks for updates automatically; rerun the installer when release notes land. Pin versions in CI with `npm exec @openai/codex@0.39.0 -- ...`.

### 2.2 Cursor Extension
- Install Cursor (VS Code fork) and sign in with an OpenAI account that has Codex access.[^cursor]
- Enable the Codex integration in Cursor settings → Labs → “OpenAI Codex (Beta)”.
- Cursor shares the same `AGENTS.md` rules as the CLI if you open the repo folder in Cursor and keep guidance in the project.

### 2.3 Optional: Codex Cloud
- Use the Cursor “Send to Cloud” button or `/cloud` command to run longer tasks.[^cloud]
- Cloud uses a clean sandbox; sync results back to your workspace before committing.

---

## 3. Configuration Layers & Best Practices

### 3.1 User scope (`~/.codex/`)
Create the folder and drop a TOML config:
```bash
mkdir -p ~/.codex
cat <<'TOML' > ~/.codex/config.toml
model = "gpt-5-codex"
model_reasoning_effort = "medium"
approval_policy = "on-request"  # untrusted | on-failure | on-request | never

[mcp_servers.context7]
command = "npx"
args = ["-y", "@upstash/context7-mcp"]
startup_timeout_ms = 30000
TOML
```

Recommendations:
- Keep secrets out of the file—load tokens through environment variables or shell profiles.[^mcp]
- If you experiment with multiple servers, rename sections (for example `[mcp_servers.docs]`).
- CLI 0.39 renames approval modes: auto -> on-failure, ask -> on-request; update old configs.
- Some legacy builds also read `~/.codex/config.json`; prefer TOML and confirm active config with `/status`.

### 3.2 Project scope (`AGENTS.md`)
- Root-level `AGENTS.md` applies to the entire repo; nested files override behavior for subdirectories.[^agents]
- Codex merges personal guidance (`~/.codex/AGENTS.md`) with project files; conflicts resolve with “nearest file wins”.
- Keep instructions concise, action-oriented, and avoid secrets. Example:
  ```markdown
  - Run tests with `npm test -- --runInBand` before committing.
  - Prefer `pnpm` scripts; no direct `node` invocations in CI configs.
  - Document new endpoints in `docs/api.md`.
  ```

### 3.3 Prompt templates & slash commands
 - Drop markdown files in `~/.codex/prompts/` to register `/alias` prompts (rolling release feature).[^release]
- Larger snippets can live in `~/.codex/templates/`; link or paste them into sessions manually.
- Name prompts descriptively (`/review`, `/tests`). Include an output contract so the assistant knows what shape you expect.

---

## 4. Codex CLI in Practice

### 4.1 Interactive workflows
```bash
cd /path/to/repo
codex              # launches REPL bound to the repo root
```
Inside the session:
- `/status` shows model, approvals, MCP servers, and active guidance.
- `/plan` toggles plan enforcement; great when you want multi-step visibility.
- Use natural language tasks: “Update the Dockerfile to use Node 20 and adjust CI accordingly.”

### 4.2 Non-interactive runs
```bash
codex exec "fix ESLint warnings and summarize changes"
```
- Useful for CI or scripts. Combine with `--approval-policy on-failure` to run unattended.
- Pass overrides inline: `codex exec -c model=gpt-5-codex-pro "…"`.

### 4.3 Approvals & safety
- Modes: `on-failure` (default heuristics), `on-request` (always review), `never` (read-only).
- Use `untrusted` when the workspace should stay read-only until you trust it.
- Override per command using flags or interactive `/approvals`.
- Watch the diff preview before approving writes; the CLI mirrors `git diff` formatting.

### 4.4 Useful flags (partial list)
| Flag | Purpose |
| --- | --- |
| `--workspace PATH` | Pin Codex to a specific directory (for monorepos or subfolders). |
| `--plan` | Require Codex to present a plan before edits. |
| `-c key=value` | Override config keys temporarily (e.g., `-c model_reasoning_effort=high`). |
| `--stream` | Stream intermediate thoughts; helpful during long tasks. |

### 4.5 Example: Debug a failing test
```bash
codex exec "investigate failing tests in packages/web, apply a fix, and propose follow-up checks"
```
Expected flow:
1. Codex inspects `package.json`/CI logs.
2. Suggests a patch (with diff). You approve.
3. CLI runs tests if prompted in guidance; verifies results.
4. Generates a summary for commit message material.

---

## 5. Cursor Extension Workflow

- **Connect to the repo**: open the same folder you use with the CLI so `AGENTS.md` is honored automatically.
- **Inline edits**: select code, press `Cmd/Ctrl+I` (Codex edit) → describe the change.
- **Side panel chat**: ask higher-level questions; use `/status` and `/plan` commands identical to the CLI.
- **Cloud handoff**: when a task is too heavy locally, click “Run in Cloud”. Cursor tracks progress and lets you pull the diff back.
- **Diff review**: Cursor shows patch previews before files are saved, mirroring the CLI’s approval UX.

Example workflow: “Refactor React auth flow”
1. Highlight `AuthProvider.tsx`, run Codex edit → “Modernize to React 18 hooks”.
2. Cursor proposes changes; you approve per file.
3. Trigger `/tests` slash prompt to auto-run project’s Jest suite via CLI integration.
4. Cursor surfaces pass/fail output in-line; additional prompts adjust code until tests pass.

---

## 6. Hands-On Scenarios

### Scenario A: Fresh project bootstrap
1. `codex exec "initialize a FastAPI template with Docker support"`.
2. Approve generated `pyproject.toml`, `Dockerfile`, GitHub Actions workflow.
3. Use `/plan` to ensure follow-up tasks (tests, docs) are queued.
4. Add repo-specific rules to `AGENTS.md` for future collaborators.

### Scenario B: Pairing with MCP documentation server
1. Install Context7 MCP using the config from §3.1.
2. In Codex, run `/status` to confirm the server registration.
3. Ask: “Using the docs MCP, summarize rate limit constraints for `POST /usage`.”
4. Codex queries the MCP, cites documentation, and updates code accordingly.

### Scenario C: Local ↔ Cloud round-trip in Cursor
1. Start an exploration in Cursor chat: “Generate load testing plan for the new API.”
2. Invoke “Run in Cloud” to let Codex analyze repository fixtures without blocking local resources.
3. When ready, click “Apply locally”; review diffs in the editor.
4. Open a terminal and run `codex exec "validate the load test scripts"` to ensure consistency.

---

## 7. Troubleshooting & Diagnostics

- **Which config is active?** Run `/status` in the CLI or Cursor. If settings look wrong, launch Codex with overrides (for example `codex -c model=gpt-5-codex`) and re-run `/status` to confirm precedence.[^config]
- **`config.json` vs `config.toml`**: Some older installers still generate JSON. If both exist, Codex prioritizes the more recent file; rename the unused one to avoid ambiguity.[^configjson]
- **MCP server fails to start**: Validate `command` exists on PATH, raise `startup_timeout_ms`, and run the MCP command manually to confirm credentials.
- **Approvals stuck in Cursor**: Toggle to the CLI and run `/approvals allow-all` temporarily, then revert to `on-failure`.
- **Windows quirks**: Run the CLI inside WSL; Cursor uses WSL paths when the repo is opened from WSL. Avoid mixing Windows and WSL Git clones.[^windows]
- **Telemetry & privacy**: Review `~/.codex/telemetry.log`; disable with `codex settings telemetry off` if required.[^security]

---

## 8. Quickstart Checklist

1. Install Codex CLI 0.39.0 and log in (`codex login`).
2. Prepare `~/.codex/config.toml` with model, approvals, and any MCP servers.
3. Add `AGENTS.md` at repo root with build/test/style guidance.
4. (Optional) Add personal `~/.codex/AGENTS.md` and prompt shortcuts.
5. Open the repo in Cursor; enable Codex integration.
6. Run `codex` and execute `/status` to confirm configuration.
7. Kick off a real task (`codex exec "run tests"`) and review diffs.
8. Capture results in CHANGELOG or PR description; iterate with `/plan` for multi-step updates.

---

## 9. Reference Commands

```bash
codex --version                 # confirm 0.39.0
codex login                     # authenticate once per machine
codex                           # interactive session bound to repo
codex exec "<task>"             # non-interactive run
codex exec -c approval_policy=on-request "…"  # require manual approvals in CI
```

---

## 10. Links & References

[^cli]: OpenAI Codex CLI docs — https://developers.openai.com/codex/cli
[^ide]: Codex IDE extension overview — https://developers.openai.com/codex/ide
[^cloud]: Codex Cloud tasks — https://developers.openai.com/codex/ide/cloud-tasks
[^agents]: AGENTS.md specification and scoping rules — https://github.com/openai/codex/blob/main/docs/agents.md
[^config]: Codex configuration reference — https://github.com/openai/codex#configuration
[^release]: Codex CLI release notes (0.39.x) — https://github.com/openai/codex/releases
[^mcp]: MCP server configuration guide — https://github.com/openai/codex/blob/main/docs/mcp.md
[^configjson]: Config file ambiguity discussion — https://www.reddit.com/r/OpenAI/comments/1n548tz/confusing_configs_of_codex_cli
[^cursor]: Cursor IDE with Codex announcement — https://cursor.sh/blog/openai-codex
[^windows]: Codex Windows & WSL guidance — https://developers.openai.com/codex/ide#windows
[^security]: Codex security & telemetry — https://developers.openai.com/codex/security
