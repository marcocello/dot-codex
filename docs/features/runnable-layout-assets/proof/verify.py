"""Generate and run the three documented layouts in disposable directories."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
from urllib.request import urlopen
import uuid


ROOT = Path(__file__).resolve().parents[4]
SCAFFOLD = ROOT / "skills/coding-prepare-environment/scripts/scaffold.py"


def run(*args, cwd, env=None, capture=False, check=True):
    return subprocess.run(
        args, cwd=cwd, env=env, text=True, capture_output=capture, check=check, timeout=220,
    )


def scaffold(parent, layout=None):
    target = parent / (layout or "default")
    selection = ["--layout", layout] if layout else []
    run(sys.executable, str(SCAFFOLD), str(target), *selection, cwd=parent)
    return target


def check_git(project, visible, ignored):
    run("git", "init", "-q", cwd=project)
    for path in visible:
        assert (project / path).is_file(), path
        result = run("git", "check-ignore", "--no-index", path, cwd=project, check=False)
        assert result.returncode == 1, path
    for path in ignored:
        run("git", "check-ignore", "--no-index", path, cwd=project, capture=True)


def task(project, label):
    tasks = json.loads((project / ".vscode/tasks.json").read_text())["tasks"]
    task = next(item for item in tasks if item["label"] == label)
    replace = lambda value: value.replace("${workspaceFolder}", str(project))
    assert Path(replace(task["options"]["cwd"])) == project
    return [replace(task["command"]), *map(replace, task["args"])]


def compose_prefix(project_name, *files):
    args = ["docker", "compose", "-p", project_name]
    for path in files:
        args.extend(("-f", path))
    return args


def request(base, path):
    with urlopen(base + path, timeout=10) as response:
        return response.read()


def service_url(prefix, project, env, service, internal_port):
    address = run(
        *prefix, "port", service, str(internal_port), cwd=project, env=env, capture=True,
    ).stdout.strip()
    return f"http://127.0.0.1:{address.rsplit(':', 1)[-1]}"


def verify_worker(project, env, project_name):
    assert set(p.name for p in project.iterdir()) == {
        "import-worker", "deployments", "docs", ".vscode", ".gitignore",
    }
    run(sys.executable, "-m", "unittest", "discover", "-s", "import-worker/tests", cwd=project)
    run(*task(project, "import:sample"), cwd=project)
    expected = [{"name": "Pencil", "quantity": 3}, {"name": "Notebook", "quantity": 2}]
    assert json.loads((project / ".local/items.json").read_bytes()) == expected
    command = task(project, "import:container")
    prefix = [*command[:2], "-p", project_name, *command[2:command.index("run")]]
    try:
        result = run(*prefix, *command[command.index("run"):], cwd=project, env=env, capture=True)
        assert json.loads(result.stdout) == expected
    finally:
        run(*prefix, "down", "--volumes", "--rmi", "local", cwd=project, env=env, check=False)
    check_git(project, ["import-worker/src/import_worker.py", ".vscode/tasks.json"],
              [".local/items.json", ".env"])
    print("Single-service layout passed in host Python and Compose", flush=True)


def verify_mixed(project, env, project_name):
    assert set(p.name for p in project.iterdir()) == {
        "website", "ask-assistant", "retrieval-api", "n8n-workflows",
        "deployments", "docs", ".vscode", ".gitignore", ".dockerignore",
    }
    start = task(project, "local:start")
    stop = task(project, "local:stop")
    assert start[:2] == stop[:2] == ["docker", "compose"]
    prefix = [*start[:2], "-p", project_name, *start[2:start.index("up")]]
    local = dict(env, WEB_PORT="0")
    release = dict(
        env, WEB_PORT="0", WEBSITE_IMAGE=project_name + "-website:proof",
        RETRIEVAL_IMAGE=project_name + "-retrieval-api:proof",
    )
    prod = compose_prefix(project_name + "-prod", "deployments/compose.yaml", "deployments/prod/compose.yaml")
    try:
        run(*prefix, "up", "--build", "-d", "--wait", "--wait-timeout", "60", cwd=project, env=local)
        url = service_url(prefix, project, local, "website", 80)
        assert b'/widget.js' in request(url, "/")
        assert b"/ask.php" in request(url, "/widget.js")
        reply = json.loads(request(url, "/ask.php?q=hours"))
        assert reply["answer"] == "Open Monday to Friday."
        assert json.loads(request(url, "/ask.php?q=unknown"))["answer"] is None
        workflow = run(*prefix, "run", "--rm", "workflows", cwd=project, env=local, capture=True, check=False)
        if workflow.returncode:
            print(workflow.stdout, workflow.stderr, file=sys.stderr)
            workflow.check_returncode()
        assert "Open Monday to Friday." in workflow.stdout, workflow.stdout
        run("docker", "tag", project_name + "-website", release["WEBSITE_IMAGE"], cwd=project, env=env)
        run("docker", "tag", project_name + "-retrieval-api", release["RETRIEVAL_IMAGE"], cwd=project, env=env)
        run(*prod, "up", "--pull", "never", "-d", "--wait", "--wait-timeout", "60", cwd=project, env=release)
        url = service_url(prod, project, release, "website", 80)
        assert json.loads(request(url, "/ask.php?q=hours")) == reply
    finally:
        run(*prod, "down", "--volumes", cwd=project, env=release, check=False)
        run("docker", "image", "rm", release["WEBSITE_IMAGE"], release["RETRIEVAL_IMAGE"],
            cwd=project, env=env, check=False, capture=True)
        run(*prefix, *stop[stop.index("down"):], "--volumes", "--rmi", "local",
            cwd=project, env=local, check=False)
    check_git(project, ["website/Dockerfile", "ask-assistant/gateway/ask.php",
                        "n8n-workflows/workflows/lookup.json", "n8n-workflows/installer/run-sample.sh"],
              [".env", "n8n-workflows/.local/state.json"])
    print("Mixed layout passed through the local and image-based website, gateway, API, and local workflow", flush=True)


def verify_web_api(project, env, project_name):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    env = dict(env, WEB_PORT="0", DB_PORT=port, COMPOSE_PROJECT_NAME=project_name)
    run(sys.executable, "deployments/local/setup.py", cwd=project, env=env)
    prefix = [
        "docker", "compose", "--env-file", "deployments/local/.env",
        "-f", "deployments/local/compose.base.yaml", "-f", "deployments/local/compose.yaml",
    ]
    try:
        run(*prefix, "up", "--build", "-d", "--wait", "--wait-timeout", "75", cwd=project, env=env)
        url = service_url(prefix, project, env, "web", 80)
        run(sys.executable, "deployments/local/smoke.py", url, cwd=project, env=env)
    finally:
        run(*prefix, "down", "--volumes", "--rmi", "local", cwd=project, env=env, check=False)
    print("Web/API layout passed the existing note smoke check", flush=True)


def main():
    with tempfile.TemporaryDirectory(prefix="layout-proof-") as directory:
        parent = Path(directory)
        env = dict(os.environ, BUILDX_CONFIG=str(parent / "buildx"))
        (parent / "buildx").mkdir()
        token = "layoutproof-" + uuid.uuid4().hex[:8]
        worker = scaffold(parent, "single-service")
        mixed = scaffold(parent, "mixed-components")
        web_api = scaffold(parent, "web-api")
        default = scaffold(parent)
        files = [p.relative_to(web_api) for p in web_api.rglob("*") if p.is_file()]
        assert sorted(files) == sorted(p.relative_to(default) for p in default.rglob("*") if p.is_file())
        assert all((web_api / p).read_bytes() == (default / p).read_bytes() for p in files)
        result = run(sys.executable, str(SCAFFOLD), str(worker), cwd=parent, check=False, capture=True)
        assert result.returncode and (worker / "import-worker/src/import_worker.py").is_file()
        verify_worker(worker, env, token + "-single")
        verify_mixed(mixed, env, token + "-mixed")
        verify_web_api(web_api, env, token + "-web")


if __name__ == "__main__":
    main()
