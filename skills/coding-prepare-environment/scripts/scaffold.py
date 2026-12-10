#!/usr/bin/env python3
"""Copy the bundled starter into an absent or empty directory."""

import argparse
import shutil
from pathlib import Path


LAYOUTS = {
    "web-api": "coding-prepare-environment/assets/react-fastapi",
    "single-service": "coding-prepare-environment/assets/single-service",
    "mixed-components": "coding-prepare-environment/assets/mixed-components",
    "fastapi": "coding-python-backend/assets/fastapi",
    "react-vite": "coding-frontend/assets/react-vite",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--layout", choices=LAYOUTS, default="web-api")
    parser.add_argument(
        "--github-actions",
        action="store_true",
        help="Include the optional GitHub Actions workflow",
    )
    args = parser.parse_args()
    target = args.destination.expanduser().absolute()
    if args.github_actions and args.layout != "web-api":
        parser.error("--github-actions is available only for the web-api layout")
    skills = Path(__file__).resolve().parents[2]
    source = skills / LAYOUTS[args.layout]
    if target.is_symlink():
        parser.error("destination must not be a symlink")
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        parser.error(
            "destination must be absent or empty; existing files are never merged"
        )
    resolved = target.resolve()
    asset_roots = {(skills / layout).parent for layout in LAYOUTS.values()}
    if asset_roots.intersection((resolved, *resolved.parents)):
        parser.error("destination must be outside the bundled template")
    ignored = shutil.ignore_patterns(
        ".git",
        ".local",
        ".n8n",
        ".venv",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        "dist",
        "build",
        "backups",
        "logs",
        "test-results",
        "playwright-report",
        "*.pyc",
        "*.egg-info",
        "*.tsbuildinfo",
    )

    def source_only(directory: str, names: list[str]) -> set[str]:
        omitted = ignored(directory, names) | {
            name for name in names if name.startswith(".env") and name != ".env.example"
        }
        if Path(directory) == source:
            omitted.update({"Makefile", "PRODUCT.md"})
        return omitted

    shutil.copytree(source, target, dirs_exist_ok=True, ignore=source_only)
    if args.github_actions:
        workflow = target / ".github/workflows/ci.yml"
        workflow.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(skills / "coding-prepare-environment/assets/ci/github-actions/web-api/ci.yml", workflow)
    print(f"Created {target}")
    print("Start with docs/README.md.")


if __name__ == "__main__":
    main()
