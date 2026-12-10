#!/usr/bin/env python3
"""Create or update VS Code tasks for a backend/frontend dev loop."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shlex
from stat import S_IMODE
from tempfile import NamedTemporaryFile
from textwrap import indent
from typing import Any

DEFAULT_BACKEND_CWD = "${workspaceFolder}/backend"
PROJECT_VENV_PYTHON = "${workspaceFolder}/.venv/bin/python"


def shell_task(label: str, command: str, cwd: str, is_background: bool) -> dict[str, Any]:
    task: dict[str, Any] = {
        "label": label,
        "type": "shell",
        "command": command,
        "options": {"cwd": cwd},
        "problemMatcher": [],
    }
    if is_background:
        task["isBackground"] = True
        task["runOptions"] = {"instanceLimit": 1}
    task["presentation"] = {"reveal": "always", "panel": "dedicated"}
    return task


def aggregate_task(label: str, depends_on: list[str]) -> dict[str, Any]:
    return {"label": label, "dependsOn": depends_on, "dependsOrder": "parallel", "problemMatcher": []}


def track_ready(task: dict[str, Any], pattern: str | None) -> None:
    if pattern:
        task["problemMatcher"] = {
            "owner": "local-run",
            # Track startup output without treating arbitrary server logs as diagnostics.
            "pattern": {"regexp": r"^(?!)()(\d+)()$", "file": 1, "line": 2, "message": 3},
            "background": {"activeOnStart": True, "beginsPattern": "^(?!)", "endsPattern": pattern},
        }


def package_command(path: Path) -> str:
    manifest = path / "package.json"
    package = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    manager = str(package.get("packageManager", "")).split("@", 1)[0]
    if not manager:
        locks = {"package-lock.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn",
                 "bun.lock": "bun", "bun.lockb": "bun"}
        detected = {manager for lock, manager in locks.items() if (path / lock).is_file()}
        if len(detected) > 1:
            raise ValueError(f"conflicting package-manager lockfiles in {path}; select an explicit command")
        manager = next(iter(detected), "npm")
    if manager not in {"npm", "pnpm", "yarn", "bun"}:
        raise ValueError(f"unsupported package manager {manager!r}; select an explicit command")
    scripts = package.get("scripts", {})
    script = "dev" if "dev" in scripts else "start" if "start" in scripts else None
    if not script:
        raise ValueError(f"no dev or start script in {manifest}; select an explicit command")
    return f"{manager} run {script}"


def selected_components(args: argparse.Namespace) -> tuple[bool, bool]:
    if args.components != "auto":
        return args.components in {"backend", "fullstack"}, args.components in {"frontend", "fullstack"}
    root = args.project_root.resolve()
    backend = vscode_cwd_to_path(root, args.backend_cwd).is_dir() or bool(args.backend_app_command) or "backend:app" in args.existing_labels
    frontend = vscode_cwd_to_path(root, args.frontend_cwd).is_dir() or bool(args.frontend_command) or "frontend" in args.existing_labels
    if not backend and not frontend:
        raise ValueError("no components found; select component paths or use --components with explicit commands")
    return backend, frontend


def generated_tasks(args: argparse.Namespace) -> list[dict[str, Any]]:
    backend, frontend = selected_components(args)
    tasks = []
    if frontend and "frontend" in args.existing_labels:
        tasks.append({"label": "frontend"})
    elif frontend:
        path = vscode_cwd_to_path(args.project_root.resolve(), args.frontend_cwd)
        command = args.frontend_command or package_command(path)
        task = shell_task("frontend", command, args.frontend_cwd, True)
        pattern = args.frontend_ready_pattern
        if not pattern and not args.frontend_command and any(path.glob("vite.config.*")):
            pattern = r"Local:.*https?://"
        track_ready(task, pattern)
        if args.frontend_depends_on:
            task["dependsOn"] = args.frontend_depends_on
            task["dependsOrder"] = "sequence"
        tasks.append(task)
    if backend:
        task = {"label": "backend:app"} if "backend:app" in args.existing_labels else backend_app_task(args)
        if args.backend_depends_on:
            task["dependsOn"] = args.backend_depends_on
            task["dependsOrder"] = "sequence"
        tasks.append(task)
        dependencies = ["backend:app"]
        if args.backend_ngrok_command:
            tasks.append(shell_task("backend:ngrok", args.backend_ngrok_command, "${workspaceFolder}", True))
            dependencies.append("backend:ngrok")
        if args.backend_down_command:
            tasks.append(shell_task("backend:down", args.backend_down_command, args.backend_cwd, False))
        tasks.append(aggregate_task("backend", dependencies))
    components = []
    if frontend:
        components.append("frontend")
    if backend:
        components.append("backend")
    tasks.append(aggregate_task("fullstack", components))
    return tasks


def backend_app_task(args: argparse.Namespace) -> dict[str, Any]:
    if args.backend_app_command:
        task = shell_task("backend:app", args.backend_app_command, args.backend_cwd, True)
        track_ready(task, args.backend_ready_pattern)
        return task
    backend_path = vscode_cwd_to_path(args.project_root.resolve(), args.backend_cwd)
    if (backend_path / "package.json").is_file():
        task = shell_task("backend:app", package_command(backend_path), args.backend_cwd, True)
        track_ready(task, args.backend_ready_pattern)
        return task
    task = shell_task("backend:app", PROJECT_VENV_PYTHON, args.backend_cwd, True)
    # Keep the resolved executable as one argument, including spaces or shell characters.
    task["type"] = "process"
    task["args"] = ["main.py"]
    module = fastapi_module(backend_path)
    if module:
        task["args"] = ["-m", "uvicorn", module, "--reload", "--host", "127.0.0.1", "--port", "8000"]
    elif not (backend_path / "main.py").is_file():
        raise ValueError(f"no Python entry point found in {backend_path}; use --backend-app-command or --use-existing LABEL")
    track_ready(task, args.backend_ready_pattern or (r"Application startup complete\." if module else None))
    return task


def vscode_cwd_to_path(project_root: Path, cwd: str) -> Path:
    if cwd.startswith("${workspaceFolder}"):
        suffix = cwd.removeprefix("${workspaceFolder}").lstrip("/")
        return project_root / suffix
    return Path(cwd)


def fastapi_module(backend_path: Path) -> str | None:
    main_path = backend_path / "main.py"
    module = "main:app"
    if not main_path.exists():
        main_path = backend_path / "app/main.py"
        module = "app.main:app"
    if not main_path.exists():
        return None
    try:
        main_source = main_path.read_text(encoding="utf-8")
    except OSError:
        return None
    if "FastAPI(" not in main_source or "app" not in main_source:
        return None
    dependency_text = read_backend_dependency_text(backend_path)
    if not dependency_text:
        return module
    return module if "fastapi" in dependency_text or "uvicorn" in dependency_text else None


def read_backend_dependency_text(backend_path: Path) -> str:
    dependency_paths = [
        backend_path / "requirements.txt",
        backend_path.parent / "requirements.txt",
        backend_path / "pyproject.toml",
        backend_path.parent / "pyproject.toml",
    ]
    dependency_text = []
    for dependency_path in dependency_paths:
        if not dependency_path.exists():
            continue
        try:
            dependency_text.append(dependency_path.read_text(encoding="utf-8").lower())
        except OSError:
            continue
    return "\n".join(dependency_text)


def mask_comments(source: str) -> str:
    # Match complete strings first so URLs, escapes and comment-like string values survive.
    string = r'"(?:\\.|[^"\\])*"'
    return re.sub(
        string + r"|//[^\r\n]*|/\*[\s\S]*?\*/",
        lambda match: match[0] if match[0].startswith('"') else re.sub(r"[^\r\n]", " ", match[0]),
        source,
    )


def mask_jsonc(source: str) -> str:
    string = r'"(?:\\.|[^"\\])*"'
    return re.sub(
        string + r"|(?<=[^\s\[{,:])\s*,(?=\s*[\]}])",
        lambda match: match[0] if match[0].startswith('"') else match[0].replace(",", " "),
        mask_comments(source),
    )


def load_existing_tasks(source: str) -> dict[str, Any]:
    data = json.loads(mask_jsonc(source))

    if not isinstance(data, dict):
        raise ValueError("tasks.json must contain a JSON object")
    tasks = data.get("tasks", [])
    if not isinstance(tasks, list):
        raise ValueError("tasks.json must contain a tasks array")
    return data


def task_labels(tasks: list[Any]) -> list[str]:
    labels = []
    for task in tasks:
        if isinstance(task, dict) and isinstance(task.get("label"), str):
            labels.append(task["label"])
    return labels


def execution_settings(task: dict[str, Any]) -> dict[str, Any]:
    settings = {key: value for key, value in task.items() if key not in {
        "label", "detail", "presentation", "problemMatcher", "isBackground", "runOptions",
    }}
    command = settings.get("command")
    # Treat a shell command as argv only when it contains no shell syntax.
    if (settings.get("type") == "shell" and not settings.get("args")
            and isinstance(command, str) and re.fullmatch(r"[\w./-]+(?: +[\w./-]+)*", command)):
        executable, *arguments = shlex.split(command)
        settings.update(type="process", command=executable, args=arguments)
    if settings.get("dependsOn") and "dependsOrder" not in settings:
        settings["dependsOrder"] = "parallel"
    return settings


def plan_tasks(
    existing: list[Any], generated: list[dict[str, Any]], replace: bool,
) -> dict[str, dict[str, Any]]:
    existing_labels = set(task_labels(existing))
    reserved = set(task_labels(generated))
    aliases = {}
    changes = {}
    for task in generated:
        label = task["label"]
        if "dependsOn" in task:
            task["dependsOn"] = [aliases.get(dep, dep) for dep in task["dependsOn"]]
        if not replace and label in existing_labels:
            print(f"Keep {label}")
            continue
        if not replace:
            matches = [
                candidate["label"] for candidate in existing
                if isinstance(candidate, dict) and isinstance(candidate.get("label"), str)
                and candidate["label"] not in reserved
                and execution_settings(candidate) == execution_settings(task)
            ]
            if len(matches) == 1:
                aliases[label] = matches[0]
                print(f"Reuse {matches[0]} for {label}")
                continue
            if matches:
                raise ValueError(f"multiple existing tasks match {label}; use --use-existing LABEL")
        previous = next((item for item in existing if isinstance(item, dict) and item.get("label") == label), None)
        if task != previous:
            changes[label] = task
            action = "Replace" if label in existing_labels else "Add"
            command = task.get("command")
            detail = (
                f"{command} {' '.join(task.get('args', []))}".rstrip() + f" in {task['options']['cwd']}"
                if command else ""
            )
            if task.get("dependsOn"):
                dependencies = f"depends on {', '.join(task['dependsOn'])}"
                detail = f"{detail}, {dependencies}" if detail else dependencies
            print(f"{action} {label} ({detail})")
    return changes


def update_tasks_jsonc(source: str, changes: dict[str, dict[str, Any]]) -> str:
    """Edit task values using offsets in the comment-masked JSON."""
    masked = mask_jsonc(source)
    with_commas = mask_comments(source)
    skip = re.compile(r"\s*")
    decode = json.JSONDecoder().raw_decode

    def next_token(offset):
        return skip.match(masked, offset).end()

    def values(start, end):
        offset = next_token(start + 1)
        while masked[offset] != end:
            value, stop = decode(masked, offset)
            yield value, offset, stop
            offset = next_token(stop)
            if masked[offset] == ",":
                offset = next_token(offset + 1)

    def append_entries(last, closing, nonempty, lines, closing_indent=""):
        needs_separator = nonempty and "," not in with_commas[last:closing]
        line_start = source.rfind("\n", 0, closing) + 1
        own_line = line_start >= last and not source[line_start:closing].strip()
        insert_at = line_start if own_line else closing
        if needs_separator and last != insert_at:
            edits.append((last, last, ","))
        prefix = "," if needs_separator and last == insert_at else ""
        content = f"{lines}\n" if own_line else f"{prefix}\n{lines}\n{closing_indent}"
        edits.append((insert_at, insert_at, content))

    root = next_token(0)
    properties = {}
    offset = next_token(root + 1)
    insert = root + 1
    while masked[offset] != "}":
        name, colon = decode(masked, offset)
        value_start = next_token(next_token(colon) + 1)
        _, insert = decode(masked, value_start)
        properties[name] = value_start
        offset = next_token(insert)
        if masked[offset] == ",":
            offset = next_token(offset + 1)

    missing = {}
    edits = []
    additions = dict(changes)
    if "version" not in properties:
        missing["version"] = "2.0.0"
    if "tasks" not in properties:
        missing["tasks"] = list(additions.values())
    else:
        start = properties["tasks"]
        last = start + 1
        nonempty = False
        for task, first, last in values(start, "]"):
            nonempty = True
            label = task.get("label") if isinstance(task, dict) else None
            if label in additions:
                value = indent(json.dumps(additions.pop(label), indent=2), "    ").lstrip()
                edits.append((first, last, value))
        if additions:
            items = ",\n".join(indent(json.dumps(task, indent=2), "    ") for task in additions.values())
            closing = decode(masked, start)[1] - 1
            append_entries(last, closing, nonempty, items, closing_indent="  ")
    if missing:
        fields = json.dumps(missing, indent=2)[2:-2]
        append_entries(insert, offset, bool(properties), fields)
    newline = "\r\n" if "\r\n" in source else "\n"
    for first, last, content in sorted(edits, reverse=True):
        content = content.replace("\n", newline)
        source = source[:first] + content + source[last:]
    load_existing_tasks(source)
    return source


def write_tasks(path: Path, source: str | None, output: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError(f"{path} is a symlink; update its target explicitly")
    current = path.read_bytes() if path.exists() else None
    expected = source.encode("utf-8") if source is not None else None
    if current != expected:
        raise ValueError(f"{path} changed while preparing tasks; rerun the command")
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_bytes(output.encode("utf-8"))
        if current is not None:
            temp.chmod(S_IMODE(path.stat().st_mode))
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", nargs="?", default=".", type=Path)
    parser.add_argument("--components", choices=["auto", "backend", "frontend", "fullstack"], default="auto")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--replace", action="store_true", help="Replace selected standard labels after reviewing their commands and dependencies")
    selection.add_argument("--use-existing", metavar="LABEL", help="Use this existing complete startup task without generating alternatives")
    parser.add_argument("--dry-run", action="store_true", help="Preview task changes without writing files")
    parser.add_argument("--frontend-command")
    parser.add_argument("--frontend-cwd", default="${workspaceFolder}/frontend/app")
    parser.add_argument("--backend-cwd", default=DEFAULT_BACKEND_CWD)
    parser.add_argument("--backend-app-command")
    parser.add_argument("--backend-down-command")
    parser.add_argument("--backend-ready-pattern")
    parser.add_argument("--frontend-ready-pattern")
    parser.add_argument("--backend-depends-on", action="append", default=[])
    parser.add_argument("--frontend-depends-on", action="append", default=[])
    parser.add_argument(
        "--backend-ngrok-command",
        help="Include an explicitly selected tunnel command; omitted for local-only startup",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    project_root = args.project_root.resolve()
    tasks_path = project_root / ".vscode" / "tasks.json"
    try:
        source = tasks_path.read_bytes().decode("utf-8") if tasks_path.exists() else None
        existing = load_existing_tasks(source) if source is not None else {"tasks": []}
        tasks = existing.get("tasks", [])
        labels = task_labels(tasks)
        if len(labels) != len(set(labels)):
            raise ValueError("duplicate task labels in .vscode/tasks.json; make them unique before adopting tasks")
        if args.use_existing:
            if args.use_existing not in labels:
                raise ValueError(f"existing task not found: {args.use_existing}")
            print(f"Reuse existing startup task: {args.use_existing}")
            return
        # A standard existing task is authoritative even when its entry point cannot be inferred.
        args.existing_labels = set() if args.replace else set(labels)
        changes = plan_tasks(tasks, generated_tasks(args), args.replace)
        if not changes:
            print(f"Unchanged {tasks_path}")
            return
        output = (
            update_tasks_jsonc(source, changes) if source is not None
            else json.dumps({"version": "2.0.0", "tasks": list(changes.values())}, indent=2) + "\n"
        )
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
    if args.dry_run:
        print(f"Preview only for {tasks_path}")
        return
    try:
        write_tasks(tasks_path, source, output)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
    print(f"Wrote {tasks_path}")


if __name__ == "__main__":
    main()
