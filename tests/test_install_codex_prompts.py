"""Tests for scripts.install_codex_prompts."""

from __future__ import annotations

import importlib
from pathlib import Path
import pytest

MODULE_PATH = "scripts.install_codex_prompts"


@pytest.fixture(name="installer")
def fixture_installer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Import the installer module with isolated config directories."""

    project_root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(project_root))
    config_home = tmp_path / "config"
    config_home.mkdir()
    monkeypatch.setenv("CODEX_PROMPTS_HOME", str(tmp_path / "prompts"))
    monkeypatch.setenv("CODEX_CONFIG_PATH", str(config_home))
    module = importlib.import_module(MODULE_PATH)
    # Refresh constants after environment overrides.
    module.DEFAULT_PROMPTS_HOME = Path(module.DEFAULT_PROMPTS_HOME)
    module.DEFAULT_CONFIG_HOME = config_home
    repo_prompts_dir = tmp_path / "repo_prompts"
    repo_prompts_dir.mkdir()
    fallback_prompts_dir = project_root / ".codex" / "prompts"
    for name in ("generate-prp.md", "execute-prp.md"):
        source = fallback_prompts_dir / name
        if source.exists():
            content = source.read_text(encoding="utf-8")
        else:
            alias = name.removesuffix(".md")
            content = f"# /{alias}\n"
        (repo_prompts_dir / name).write_text(content, encoding="utf-8")
    module.REPO_PROMPTS_DIR = repo_prompts_dir
    return module


def test_happy_path_install(
    tmp_path: Path, installer, capsys: pytest.CaptureFixture[str]
):
    """Installer copies prompts to the destination directory."""

    dest = tmp_path / "install"
    exit_code = installer.main(["--dest", str(dest)])
    assert exit_code == 0
    copied = sorted(p.name for p in dest.glob("*.md"))
    assert copied == ["execute-prp.md", "generate-prp.md"]
    output = capsys.readouterr().out
    assert "Installed prompts" in output
    assert "Restart Codex" in output


def test_dry_run_lists_actions(
    tmp_path: Path, installer, capsys: pytest.CaptureFixture[str]
):
    """Dry run prints planned actions without writing files."""

    dest = tmp_path / "dry"
    exit_code = installer.main(["--dest", str(dest), "--dry-run"])
    assert exit_code == 0
    assert not dest.exists()
    output = capsys.readouterr().out
    assert "dry run" in output.lower()
    assert "No files were written" in output


def test_never_policy_requires_force(
    tmp_path: Path,
    installer,
    capsys: pytest.CaptureFixture[str],
):
    """The script blocks installs when approval_policy is 'never' unless forced."""

    config_file = installer.DEFAULT_CONFIG_HOME / "config.toml"
    config_file.write_text("approval_policy = 'never'\n", encoding="utf-8")
    dest = tmp_path / "blocked"
    exit_code = installer.main(["--dest", str(dest)])
    assert exit_code == 2
    output = capsys.readouterr().out
    assert "approval_policy='never'" in output
    assert "prevents writing" in output


def test_never_policy_allows_dry_run(
    tmp_path: Path,
    installer,
    capsys: pytest.CaptureFixture[str],
):
    """Dry run bypasses the 'never' approval policy guard to preview work."""

    config_file = installer.DEFAULT_CONFIG_HOME / "config.toml"
    config_file.write_text("approval_policy = 'never'\n", encoding="utf-8")
    dest = tmp_path / "preview"
    exit_code = installer.main(["--dest", str(dest), "--dry-run"])
    assert exit_code == 0
    assert not dest.exists()
    output = capsys.readouterr().out
    assert "dry run" in output.lower()
    assert "approval_policy='never'" in output


def test_force_overwrites_existing_prompt(tmp_path: Path, installer):
    """Force flag overwrites existing prompt files."""

    dest = tmp_path / "overwrite"
    dest.mkdir(parents=True)
    existing = dest / "generate-prp.md"
    existing.write_text("stale", encoding="utf-8")
    exit_code = installer.main(["--dest", str(dest), "--force"])
    assert exit_code == 0
    content = existing.read_text(encoding="utf-8")
    assert "# /generate-prp" in content
