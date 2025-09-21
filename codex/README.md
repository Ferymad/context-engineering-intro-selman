# Codex Prompt Bundle

This folder contains the slash-prompt templates and reference configuration used by the
Context Engineering framework. Install the prompts with the included script so `/generate-prp` and
`/execute-prp` are available in Codex CLI and Cursor.

## Files
- `prompts/generate-prp.md` – Creates a Product Requirements Prompt from an initial brief.
- `prompts/execute-prp.md` – Drives implementation work from a generated PRP.
- `config/config.toml.example` – Sample Codex CLI configuration tuned for this repository.

## Installation
```bash
python scripts/install_codex_prompts.py --dry-run
python scripts/install_codex_prompts.py
```
Restart Codex after installation so it reloads the prompt directory. Use `--dest <path>` to install
into a non-default prompts folder.

## Configuration
Copy `config/config.toml.example` to `~/.codex/config.toml` and adjust the model, approval policy,
and MCP servers for your environment. Avoid checking secrets into version control.
