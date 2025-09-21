# Project Planning Notes

## Architecture Overview
- Repository provides a Codex-first context engineering workflow with PRP assets stored under
  `PRPs/` and reusable prompt templates in `codex/prompts/`.
- Root `AGENTS.md` governs automation behavior; nested guidance files may override for
  subcomponents when necessary.
- Python utilities live in `scripts/`; tests mirror module placement inside `tests/`.
- Documentation is organized under `docs/` with migration notes, and quickstart instructions live
  within `codex/README.md`.

## Patterns & Conventions
- Maintain deterministic slash-prompt files beginning with `# /alias` headings and clear execution
  procedures.
- Use dataclasses or Pydantic models for installer scripts to capture configuration cleanly.
- Keep validation commands centralized in documentation so contributors can run lint, type checks,
  and tests consistently via `uv`.
- Reuse example content from `examples/docs-codex/` to keep instructions aligned with Codex CLI
  0.39.0 behavior.

## Outstanding Ideas
- Consider adding a `Makefile` helper for prompt installation if community feedback requests it.
- Evaluate MCP server templates for common documentation sources in future iterations.
