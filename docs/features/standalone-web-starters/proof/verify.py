"""Generate and independently run the standalone starters."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import uuid


ROOT = Path(__file__).resolve().parents[4]
SCAFFOLD = ROOT / "skills/coding-prepare-environment/scripts/scaffold.py"


def run(*args, cwd, env, capture=False, check=True):
    return subprocess.run(
        args, cwd=cwd, env=env, text=True, capture_output=capture, check=check, timeout=220,
    )


def generate(root, layout, env):
    path = root / layout
    run(sys.executable, str(SCAFFOLD), str(path), "--layout", layout, cwd=root, env=env)
    attempt = run(sys.executable, str(SCAFFOLD), str(path), cwd=root, env=env, capture=True, check=False)
    assert attempt.returncode != 0 and "destination must be absent or empty" in attempt.stderr
    return path


def verify_files(root, component, lock, env):
    assert set(p.name for p in root.iterdir()) == {component, ".vscode", ".gitignore", "docs"}
    run("git", "init", "-q", cwd=root, env=env)
    for path in (f"{component}/{lock}", f"{component}/Dockerfile", ".vscode/tasks.json"):
        assert (root / path).is_file()
        result = run("git", "check-ignore", "--no-index", path, cwd=root, env=env, check=False)
        assert result.returncode == 1, path
    for path in (f"{component}/.env", ".venv/example", f"{component}/node_modules/example", f"{component}/dist/example"):
        run("git", "check-ignore", "--no-index", path, cwd=root, env=env, capture=True)


def task(root, label, env):
    tasks = json.loads((root / ".vscode/tasks.json").read_text())["tasks"]
    config = next(item for item in tasks if item["label"] == label)
    options = config["options"]

    def expand(value):
        return value.replace("${workspaceFolder}", str(root))

    command = [expand(config["command"]), *map(expand, config["args"])]
    return command, Path(expand(options["cwd"])), dict(env, **{
        key: expand(value) for key, value in options.get("env", {}).items()
    })


def request(base, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    with urlopen(Request(base + path, data=data, headers={"Content-Type": "application/json"}), timeout=3) as reply:
        return reply.read()


def ready(base, path):
    deadline = time.monotonic() + 30
    while True:
        try:
            return request(base, path)
        except (URLError, OSError):
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.25)


@contextmanager
def host(root, label, env):
    command, cwd, context = task(root, label, env)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    command[command.index("--port") + 1] = str(port)
    server = subprocess.Popen(command, cwd=cwd, env=context, start_new_session=True)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        try:
            os.killpg(server.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        server.wait(timeout=15)


@contextmanager
def docker_app(root, component, name, port, env, network=None):
    image = name + ":proof"
    run("docker", "build", "-t", image, component, cwd=root, env=env)
    network_args = ["--network", network, "--network-alias", "app"] if network else []
    try:
        run("docker", "run", "--rm", "-d", "--name", name,
            "-p", f"127.0.0.1::{port}", *network_args, image, cwd=root, env=env)
        published = run("docker", "port", name, str(port), cwd=root, env=env, capture=True).stdout.strip()
        yield f"http://127.0.0.1:{published.rsplit(':', 1)[-1]}"
    finally:
        run("docker", "stop", "-t", "5", name, cwd=root, env=env, check=False)
        run("docker", "image", "rm", image, cwd=root, env=env, check=False)


def api_contract(base):
    assert json.loads(ready(base, "/api/ready")) == {"status": "ready"}
    assert json.loads(request(base, "/api/health")) == {"status": "ok"}
    assert json.loads(request(base, "/api/echo", {"message": " Test "})) == {"message": "Test"}
    try:
        request(base, "/api/echo", {"message": "   "})
    except HTTPError as error:
        assert error.code == 422
    else:
        raise AssertionError("Blank messages must be rejected")


def verify_api(root, name, env):
    verify_files(root, "backend", "uv.lock", env)
    for label in ("api:install", "api:check"):
        cmd, cwd, context = task(root, label, env)
        run(*cmd, cwd=cwd, env=context)
    assert (root / ".venv/bin/python").is_file()
    run("uv", "run", "--frozen", "ruff", "check", ".", cwd=cwd, env=context)
    with host(root, "api:start", env) as base:
        api_contract(base)
    with docker_app(root, "backend", name, 8000, env) as base:
        api_contract(base)
    print("FastAPI passed independently on the host and in Docker", flush=True)


def verify_web(root, name, env):
    verify_files(root, "frontend", "package-lock.json", env)
    for label in ("web:install", "web:check"):
        cmd, cwd, context = task(root, label, env)
        run(*cmd, cwd=cwd, env=context)
    with host(root, "web:start", env) as base:
        assert b'id="root"' in ready(base, "/")
        assert b"App" in request(base, "/src/main.tsx")
    network = name + "-net"
    run("docker", "network", "create", network, cwd=root, env=env)
    try:
        with docker_app(root, "frontend", name, 80, env, network) as base:
            assert b'id="root"' in ready(base, "/")
            assert b'id="root"' in request(base, "/example/client/route")
            lock = json.loads((root / "frontend/package-lock.json").read_text())
            version = lock["packages"]["node_modules/@playwright/test"]["version"]
            image = f"mcr.microsoft.com/playwright:v{version}-noble"
            run("docker", "run", "--rm", "--init", "--network", network,
                "-v", f"{root / 'frontend'}:/fixture:ro", "-w", "/tmp", image, "bash", "-lc",
                "cp /fixture/package*.json /fixture/playwright.config.ts . && cp -R /fixture/tests . "
                "&& npm ci && BASE_URL=http://app npm run test:e2e", cwd=root, env=env)
    finally:
        run("docker", "network", "rm", network, cwd=root, env=env, check=False)
    print("React/Vite passed independently in development and in the static container", flush=True)


def main():
    with tempfile.TemporaryDirectory(prefix="standalone-proof-") as directory:
        root = Path(directory)
        env = dict(os.environ, BUILDX_CONFIG=str(root / "buildx"),
                   UV_CACHE_DIR=str(root / "uv-cache"), UV_PYTHON_INSTALL_DIR=str(root / "uv-python"),
                   npm_config_cache=str(root / "npm-cache"))
        (root / "buildx").mkdir()
        token = "starterproof-" + uuid.uuid4().hex[:8]
        default = root / "default"
        run(sys.executable, str(SCAFFOLD), str(default), cwd=root, env=env)
        assert (default / "backend/app/main.py").is_file() and (default / "frontend/app/package.json").is_file()
        verify_api(generate(root, "fastapi", env), token + "-api", env)
        verify_web(generate(root, "react-vite", env), token + "-web", env)


if __name__ == "__main__":
    main()
