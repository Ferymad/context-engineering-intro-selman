# Codex Workspace Operations Handbook
Version 1.0 • 2025-09-21  
Intended reader: Codex CLI automation

## Overview
| Surface | Run Context | Primary Role | Key Notes |
| --- | --- | --- | --- |
| Codex CLI 0.39.0 | Local shell / CI | Direct edits, scripted runs | Defaults to `o4-mini`; `codex-mini-latest` also available; stable 0.39.0 (pre-release 0.40.0-alpha.1); prefer `GPT-5-Codex` for cloud; override with `--model`. |
| Cursor with Codex | VS Code-compatible IDE | Structured conversations, inline diffs | Shares `AGENTS.md` guidance; can offload to Codex Cloud and pull back results. |
| Codex Cloud | OpenAI sandbox | Long or resource-heavy tasks | Triggered from Cursor or web UI; cannot see local-only files—sync changes back. |

> **Note:** Codex resolves guidance by walking from repo root `AGENTS.md` inward, then layering personal files from `~/.codex/`.

## Prerequisites
- Ubuntu LTS 22.04+ (or WSL2 on Windows) with sudo access for tooling.
- Node.js ≥ 18.x with npm (or Homebrew on macOS) to install the CLI.
- Git configured for the workspace; ensure repos live entirely within WSL on Windows.
- OpenAI account with Codex access and network reach to OpenAI endpoints.
- Optional: `npx` availability for MCP servers and slash-prompt tooling.

## Installation
1. Ensure system packages are up to date (`sudo apt update && sudo apt upgrade -y` on Ubuntu/WSL).
2. Install or upgrade Node.js 18+ and npm (use distro packages or `nvm`; macOS may use Homebrew).
3. Install Codex CLI: `npm install -g @openai/codex` (or `brew install codex` on macOS).
4. Verify install and version: `codex --version` ⇒ expect `0.39.0`; rerun installer when upgrading.
5. Authenticate once per machine: `codex login` and follow the browser prompt.
6. Install Cursor, sign in with the Codex-enabled OpenAI account, and enable “OpenAI Codex (Beta)” under Settings → Labs.
7. (Optional) Confirm Codex Cloud access in Cursor and test the “Run in Cloud” button on a sample task.
8. Run an initial `codex` session in the repo, execute `/status`, and confirm workspace, model, approvals, and MCP status.

> **Note:** On Windows, always launch the CLI and Cursor from within the WSL-mounted repository to avoid path mismatches.

## Configuration Layers
- **User scope (`~/.codex/`)**  
  - Create the directory and manage preferences in `config.toml` (preferred).  
  - Sample baseline:
    ```toml
    model = "gpt-5-codex"
    model_reasoning_effort = "medium"  # low | medium | high
    approval_policy = "on-request"        # untrusted | on-failure | on-request | never

    [mcp_servers.context7]
    command = "npx"
    args = ["-y", "@upstash/context7-mcp"]
    env = { UPSTASH_REDIS_REST_URL = "<url>", UPSTASH_REDIS_REST_TOKEN = "<token>" }
    startup_timeout_ms = 30000
    ```
  - Keep secrets out of files; inject via environment variables or shell profiles.
  - CLI 0.39 renames approval modes: auto -> on-failure, ask -> on-request; update older configs.
  - Use `/status` to confirm which config file is active; if both `config.toml` and `config.json` exist, disable the unused one or rely on `codex -c key=value` to verify precedence.

- **Approval modes**  
  - `on-failure` (default heuristics), `on-request` (always review), `never` (read-only).
  - Use `untrusted` when the workspace should stay read-only until trust is granted.
  - Override per run with `codex exec -c approval_policy=on-request "<task>"` or `/approvals` inside sessions.

- **Personal guidance & prompts**  
  - Optional `~/.codex/AGENTS.md` supplies personal defaults that merge beneath project files.  
  - Slash prompts live under `~/.codex/prompts/*.md`; ensure each file starts with `# /alias` and describe output expectations. Treat this as a rolling, version-dependent feature.  
  - Larger reusable snippets can be stored under `~/.codex/templates/` (community convention).

- **MCP servers**  
  - Define each server under `[mcp_servers.*]`; Codex currently supports stdio transports.  
  - Increase `startup_timeout_ms` for slower services and validate binaries on PATH (`npx`, `python`, etc.).

## Workspace Guidance (AGENTS.md)
- Place a concise, action-oriented `AGENTS.md` at the repository root to govern the entire tree; nested `AGENTS.md` files override for subdirectories.
- Keep instructions deterministic and secret-free; focus on testing, build, review, or domain-specific rules.
- Example root guidance:
  ```markdown
  - Build: npm ci && npm run build
  - Test: npm test -- --runInBand
  - Style: Use Prettier defaults; avoid wildcard imports.
  - Docs: Update docs/api.md when endpoints change.
  ```
- Personal `~/.codex/AGENTS.md` merges beneath project files; the nearest file to the working directory wins on conflicts.
- Document expected approval policies or prohibited actions to keep automation aligned with team norms.

## Daily Operations (CLI + Cursor)
- **CLI workflows**
  - `codex` launches a REPL bound to the repo; use `/status`, `/plan`, `/approvals`, `/model`, and `/mcp` to inspect context.
  - Toggle plan enforcement with `/plan on` when multi-step transparency is required.
  - Use natural-language commands for edits, or `codex exec "<task>"` for non-interactive runs (CI, cron).
  - Override configuration inline with `-c key=value` for ad-hoc tasks (`-c model_reasoning_effort=high` for complex work).
  - Review diff previews before approvals; the CLI mirrors `git diff` output.

- **Cursor workflows**
  - Open the same repo in Cursor to inherit `AGENTS.md`; initiate tasks via chat or inline selections.
  - Use inline diff approval for each file; Cursor honors approval policy settings from the CLI config.
  - Kick off `/review`, `/tests`, or custom slash prompts directly in the IDE for reusable automation.
  - Trigger “Run in Cloud” for long-running analyses; once complete, apply patches locally and re-run checks via the CLI.

- **Cloud handoff loop**
  1. Start exploration in Cursor (e.g., architecture analysis).
  2. Invoke cloud execution for heavy compute.
  3. Pull generated diffs back to the local workspace.
  4. Validate locally with `codex exec` or project scripts before committing.

> **Note:** When MCP integration is active, `/status` reports server health; failures typically stem from missing binaries or slow startup.

## Optimization Patterns
- Adjust `model_reasoning_effort` per task to balance latency vs depth; default to `medium`, elevate to `high` for refactors or architecture work.
- Enforce `/plan` on complex stories to generate machine-readable step lists before commits.
- Combine CLI and Cursor: use Cursor for context-rich edits, then `codex exec "run tests"` in the terminal to validate and summarize.
- Leverage slash prompts (`/review`, `/tests`, custom templates) for repeatable review/test flows; keep prompts updated in `~/.codex/prompts/`.
- Register MCP servers (docs, metrics, ticketing) to allow Codex to cite external sources without manual copying.
- Use `--workspace <path>` in monorepos to constrain Codex diffusion and respect localized `AGENTS.md`.

## Troubleshooting
- **Unexpected settings**: Run `/status`; if values differ, check for lingering `config.json` and remove or rename it so `config.toml` is authoritative.
- **MCP server fails to start**: Verify the command exists on PATH, run it manually, increase `startup_timeout_ms`, and ensure required environment variables are exported.
- **Approvals stuck in Cursor**: Temporarily switch to CLI and run `/approvals allow-all`, then revert to your desired policy.
- **Windows path issues**: Keep repositories and Git operations inside WSL; avoid mixing Windows and WSL copies to prevent path translation bugs.
- **Legacy instruction files**: If `CODEX.md` or `instructions.md` exist, migrate contents into appropriate `AGENTS.md` files to avoid conflicting guidance.
- **Telemetry concerns**: Review `~/.codex/telemetry.log`; disable via `codex settings telemetry off` if required by policy.

## Checklists
**Setup Checklist**
- [ ] Codex CLI 0.39.0 installed and `codex --version` verified.
- [ ] `codex login` completed; authentication token stored.
- [ ] `~/.codex/config.toml` created with model, approvals, and necessary MCP servers.
- [ ] Repo-level `AGENTS.md` authored and committed.
- [ ] Cursor Codex integration enabled and workspace opened from the same path (or WSL on Windows).

**Daily Operations Checklist**
- [ ] Run `/status` at session start to confirm model, approvals, MCP servers, and guidance.
- [ ] Toggle `/plan` for multi-step tasks; clear pending plans once complete.
- [ ] Execute `codex exec "run tests"` (or project equivalent) before approving large diffs.
- [ ] Sync Cursor cloud results back locally and re-validate changes.
- [ ] Review telemetry/logs weekly for anomalies or policy compliance.

## Reference Commands
```bash
codex --version
codex login
codex                           # interactive REPL at repo root
codex exec "<task>"             # non-interactive run
codex exec -c approval_policy=on-request "<task>"
codex exec -c model_reasoning_effort=high "<task>"
codex -c mcp_servers.context7.startup_timeout_ms=45000  # override on launch
```

## Link Appendix
```
OpenAI Developers — Codex CLI: https://developers.openai.com/codex/cli
OpenAI Developers — Codex IDE: https://developers.openai.com/codex/ide
OpenAI Developers — Codex Cloud Tasks: https://developers.openai.com/codex/ide/cloud-tasks
openai/codex repository & configuration docs: https://github.com/openai/codex
Context7 MCP package: https://www.npmjs.com/package/@upstash/context7-mcp
```

## Maintenance & Verification
- Confirm `codex --version` reports `0.39.0`; upgrade if newer release required.
- Run `codex -c model=gpt-5-codex /status` to confirm effective configuration and MCP server health.
- Execute `codex exec "run smoke tests and summarize results"` to validate automation readiness.
- Review repo and personal `AGENTS.md` for outdated guidance each sprint; adjust as practices evolve.
- Re-test Cursor cloud handoff quarterly to ensure tokens, approvals, and diff syncing remain healthy.

> **Self-check:** Coverage includes setup, configuration, day-to-day operation, cloud/IDE interplay, troubleshooting, and actionable checklists.
