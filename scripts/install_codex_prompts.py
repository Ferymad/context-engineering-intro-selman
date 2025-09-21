"""Install Codex slash-prompt templates for the Context Engineering workflow."""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError as exc:  # pragma: no cover
    raise SystemExit("Python 3.11+ is required to run this installer.") from exc

REPO_ROOT = Path(__file__).resolve().parent.parent
REPO_PROMPTS_DIR = REPO_ROOT / "codex" / "prompts"
DEFAULT_PROMPTS_HOME = Path(
    os.getenv("CODEX_PROMPTS_HOME", "~/.codex/prompts")
).expanduser()
DEFAULT_CONFIG_HOME = Path(os.getenv("CODEX_CONFIG_PATH", "~/.codex")).expanduser()


@dataclass(slots=True)
class PromptSpec:
    """Describe a prompt alias and file copy behaviour."""

    alias: str
    source: Path
    destination_dir: Path
    overwrite: bool = False

    @property
    def destination(self) -> Path:
        """Return the destination file path."""

        return self.destination_dir / f"{self.alias}.md"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command line arguments."""

    parser = argparse.ArgumentParser(
        description="Install Codex prompt templates for this repository."
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=DEFAULT_PROMPTS_HOME,
        help="Prompt installation directory (default: %(default)s).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without writing files.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing prompt files and bypass approval safeguards.",
    )
    return parser.parse_args(argv)


def gather_prompt_specs(destination_dir: Path, overwrite: bool) -> list[PromptSpec]:
    """Build the prompt specification list for installation."""

    return [
        PromptSpec(
            alias="generate-prp",
            source=REPO_PROMPTS_DIR / "generate-prp.md",
            destination_dir=destination_dir,
            overwrite=overwrite,
        ),
        PromptSpec(
            alias="execute-prp",
            source=REPO_PROMPTS_DIR / "execute-prp.md",
            destination_dir=destination_dir,
            overwrite=overwrite,
        ),
    ]


def detect_approval_policy(config_home: Path) -> tuple[str | None, Path | None]:
    """Return the configured approval policy and file path when available."""

    env_policy = os.getenv("CODEX_APPROVAL_POLICY")
    if env_policy:
        return env_policy.strip(), None

    toml_path = config_home / "config.toml"
    if toml_path.exists():
        with toml_path.open("rb") as stream:
            data = tomllib.load(stream)
        policy = data.get("approval_policy")
        if isinstance(policy, str):
            return policy.strip(), toml_path

    json_path = config_home / "config.json"
    if json_path.exists():
        with json_path.open("r", encoding="utf-8") as stream:
            try:
                data = json.load(stream)
            except json.JSONDecodeError:
                data = {}
        policy = data.get("approval_policy")
        if isinstance(policy, str):
            return policy.strip(), json_path

    return None, None


def ensure_sources_exist(specs: Iterable[PromptSpec]) -> None:
    """Verify that all source prompt files exist."""

    missing = [spec.source for spec in specs if not spec.source.exists()]
    if missing:
        formatted = "\n".join(str(path) for path in missing)
        raise FileNotFoundError(
            f"Prompt sources missing:\n{formatted}\nRun from the repository root and retry."
        )


def copy_prompt(spec: PromptSpec) -> None:
    """Copy a prompt file to the destination directory."""

    if spec.destination.exists() and not spec.overwrite:
        raise FileExistsError(
            f"Destination already exists: {spec.destination}. Use --force to overwrite."
        )
    spec.destination.parent.mkdir(parents=True, exist_ok=True)
    content = spec.source.read_text(encoding="utf-8")
    spec.destination.write_text(content, encoding="utf-8")


def print_summary(specs: Iterable[PromptSpec], dry_run: bool) -> None:
    """Print an installation summary for the user."""

    header = "Planned prompt actions (dry run):" if dry_run else "Installed prompts:"
    print(header)
    for spec in specs:
        verb = "would copy" if dry_run else "copied"
        print(f"  - {verb} {spec.source.name} -> {spec.destination}")
    if dry_run:
        print(
            "No files were written. Use the command without --dry-run to install prompts."
        )
    else:
        print(
            "Restart Codex CLI or Cursor after install so /generate-prp and /execute-prp register."
        )


def log_approval_policy(policy: str | None, source_path: Path | None) -> None:
    """Report the detected approval policy for transparency."""

    if policy is None:
        print("Approval policy not detected; proceeding with defaults (on-failure).")
        return
    location = "environment" if source_path is None else source_path
    print(f"Detected approval_policy='{policy}' from {location}.")


def main(argv: list[str] | None = None) -> int:
    """Entry point for the prompt installation script."""

    args = parse_args(argv)
    destination = args.dest.expanduser().resolve()
    specs = gather_prompt_specs(destination, args.force)
    ensure_sources_exist(specs)

    policy, policy_source = detect_approval_policy(DEFAULT_CONFIG_HOME)
    log_approval_policy(policy, policy_source)

    if args.dry_run:
        print_summary(specs, dry_run=True)
        return 0

    if policy == "never" and not args.force:
        print(
            "Approval policy 'never' prevents writing prompts. Re-run with --force to proceed."
        )
        return 2

    for spec in specs:
        copy_prompt(spec)

    print_summary(specs, dry_run=False)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
