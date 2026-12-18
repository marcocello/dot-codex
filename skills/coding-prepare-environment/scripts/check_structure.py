#!/usr/bin/env python3
"""Report full-stack layout deviations without modifying the repository."""

import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Repository root to inspect")
    parser.add_argument("--environment", action="append", default=[], help="Additional named deployment environment")
    parser.add_argument("--allow-root", action="append", default=[], help="Explicitly accepted additional root entry")
    parser.add_argument("--tooling", action="append", default=[], help="Accepted shared tooling directory directly under deployments/")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error("repository root must be an existing directory")
    environments = {"local", "dev", "prod", *args.environment}
    if any(not item or item in (".", "..") or "/" in item or "\\" in item for item in environments):
        parser.error("environment must be a single directory name")
    tooling = set(args.tooling)
    if tooling & environments or any(not item or item in (".", "..") or "/" in item or "\\" in item for item in tooling):
        parser.error("tooling must be a separate directory name, outside the selected environments")
    expected_root = {"apps", "app", "backend", "frontend", "deployments", "docs", "pipelines", ".git", ".gitignore", ".vscode", "AGENTS.md", "AGENTS.override.md", ".agents", ".codex", ".venv", "node_modules", ".DS_Store", *args.allow_root}
    errors = []
    warnings = []
    for path in sorted(root.iterdir()):
        if path.is_dir() and path.name in {".ruff_cache", ".mypy_cache", ".pytest_cache", "__pycache__"}:
            continue
        if path.name not in expected_root:
            warnings.append(f"root entry needs ownership review: {path.name}")
    deployments = root / "deployments"
    if not deployments.is_dir():
        errors.append("missing deployments/")
    else:
        for path in sorted(deployments.iterdir()):
            if path.name in tooling and path.is_dir():
                continue
            if path.name not in environments:
                errors.append(f"unexpected deployments entry: {path.name}")
        for environment in sorted(environments):
            directory = deployments / environment
            if not directory.is_dir():
                errors.append(f"missing deployments/{environment}/")
                continue
            if environment == "local":
                continue
            for path in sorted(directory.iterdir()):
                if path.name not in {"tf", "k8s"}:
                    errors.append(f"unexpected deployments/{environment} entry: {path.name}")
            for name in ("tf", "k8s"):
                target = directory / name
                if not target.is_dir():
                    errors.append(f"missing deployments/{environment}/{name}/")
                elif name == "tf" and not any(target.rglob("*.tf")):
                    warnings.append(f"no Terraform configuration in deployments/{environment}/tf/")
                elif name == "k8s" and not any(next(target.rglob(f"*.{ext}"), None) for ext in ("yaml", "yml", "json")):
                    warnings.append(f"no Kubernetes manifests in deployments/{environment}/k8s/")
    for item in errors:
        print(f"FAIL: {item}")
    for item in warnings:
        print(f"REVIEW: {item}")
    if not errors and not warnings:
        print("PASS: environment directory structure")
    print("Structure only: root ownership, configuration validity, CI, security and runtime are not verified.")
    return 1 if errors or warnings else 0


if __name__ == "__main__":
    raise SystemExit(main())
