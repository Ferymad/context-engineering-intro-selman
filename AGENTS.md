# Context Engineering Framework • Codex Guidance

- Have a human run `/status` at session start to confirm model `gpt-5-codex`, approval policy,
  MCP servers, and active guidance, then relay the details; the agent cannot execute the slash
  command directly.
- Turn `/plan on` for multi-step or multi-file tasks; keep plan entries updated as work progresses.
- Use the provided Python virtual environment (`venv_linux`) for all commands that run Python
  code, tests, or formatters.
- Implement features in Python following PEP 8 and type hints; prefer modules under 500 lines and
  split functionality when approaching that limit.
- Structure agents with dedicated modules: `agent.py`, `tools.py`, and `prompts.py` when
  applicable. Keep imports relative within packages.
- Load environment variables via `python_dotenv.load_dotenv()` before accessing configuration.
- For any substantial change, create or update Pytest coverage with at least one happy path, edge
  case, and failure case inside `tests/`, mirroring the application package layout.
- Run project validations before summarizing results: `uv run ruff check scripts/ tests/ --fix`,
  `uv run black scripts/ tests/`, `uv run mypy scripts/install_codex_prompts.py`, and
  `uv run pytest tests/ -v`.
- Document non-obvious logic with concise comments that explain intent (`# Reason:` when helpful)
  and update associated Markdown guides when behavior or setup shifts.
- When adding Codex prompts, use the installer script (`python scripts/install_codex_prompts.py`)
  or `make install-codex-prompts` if available, then restart Codex to register aliases.
- Keep Markdown lines under 100 characters and update `README.md`, `docs/`, or `INITIAL.md` when
  instructions, tooling, or setup steps change.
- Record new or completed work in `TASK.md` and revisit `PLANNING.md` when architecture or patterns
  evolve.
