"""Exercise scaffold layout, preservation, setup, rendering, and Git visibility."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/scaffold.py"


class ScaffoldTests(unittest.TestCase):
    def test_assets_do_not_contain_personal_paths_or_email_addresses(self):
        assets = SCRIPT.parents[1] / "assets"
        personal = re.compile(r"(?i)(?:/users/[^/\s]+/|/home/[^/\s]+/|[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,})")
        for path in assets.rglob("*"):
            if not path.is_file():
                continue
            try:
                content = path.read_text()
            except (UnicodeDecodeError, OSError):
                continue
            self.assertIsNone(personal.search(content), path)

    def test_documented_trees_match_generated_starters(self):
        examples = SCRIPT.parents[1] / "assets" / "layouts"
        layouts = set()
        with tempfile.TemporaryDirectory() as directory:
            for guide in ("single-service", "web-api", "mixed-components"):
                for tree in re.findall(r"```text\n(.*?)\n```", (examples / f"{guide}.md").read_text(), re.S):
                    root, *entries = tree.splitlines()
                    layout = root.removesuffix("/")
                    with self.subTest(layout=layout):
                        self.assertNotIn(layout, layouts)
                        layouts.add(layout)
                        target = Path(directory) / layout
                        subprocess.run(
                            [sys.executable, str(SCRIPT), str(target), "--layout", layout],
                            check=True, capture_output=True,
                        )
                        parents = [Path()]
                        expected = set()
                        for entry in entries:
                            prefix, name = re.fullmatch(r"((?:│   |    )*)(?:├── |└── )(.+)", entry).groups()
                            depth = len(prefix) // 4
                            path = parents[depth] / name.rstrip("/")
                            parents[depth + 1:] = [path]
                            expected.add(path.as_posix() + ("/" if name.endswith("/") else ""))
                        actual = {
                            path.relative_to(target).as_posix() + ("/" if path.is_dir() else "")
                            for path in target.rglob("*")
                        }
                        self.assertEqual(expected, actual)
        self.assertEqual(layouts, {"fastapi", "react-vite", "single-service", "web-api", "mixed-components"})

    def test_generated_root_and_private_setup(self):
        with tempfile.TemporaryDirectory(prefix="scaffold test ") as directory:
            target = Path(directory) / "new project"
            run = subprocess.run(
                [sys.executable, str(SCRIPT), str(target)], capture_output=True
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(
                {path.name for path in target.iterdir()},
                {".vscode", "backend", "frontend", "docs", "deployments", "pipelines", ".gitignore"},
            )
            for relative in (
                "backend/app/main.py",
                "backend/uv.lock",
                "backend/migrations/versions/0001_create_notes.py",
                "frontend/app/package-lock.json",
                "frontend/app/Dockerfile",
                "frontend/app/.dockerignore",
                "docs/README.md",
                "deployments/local/compose.base.yaml",
                "deployments/local/compose.yaml",
                "deployments/local/.env.example",
                "deployments/local/production-preview/compose.yaml",
                "deployments/prod/k8s/migrate.json",
                "deployments/dev/tf/main.tf",
                "deployments/prod/tf/main.tf",
                "pipelines/azure-pipelines.yml",
                "pipelines/release.sh",
                ".vscode/tasks.json",
            ):
                self.assertTrue((target / relative).is_file(), relative)
            self.assertFalse((target / ".venv").exists())
            self.assertFalse((target / "deployments/local/.env").exists())
            self.assertFalse((target / ".github").exists())
            self.assertEqual({p.name for p in (target / "deployments").iterdir()}, {"local", "dev", "prod"})
            for environment in ("dev", "prod"):
                self.assertEqual({p.name for p in (target / "deployments" / environment).iterdir()}, {"tf", "k8s"})
            check = subprocess.run(
                [sys.executable, str(SCRIPT.parent / "check_structure.py"), str(target)],
                capture_output=True, text=True,
            )
            self.assertEqual(check.returncode, 0, check.stdout)

            tasks = {
                task["label"]: task
                for task in json.loads((target / ".vscode/tasks.json").read_text())["tasks"]
            }
            self.assertEqual(tasks["fullstack"]["dependsOn"], ["containers:up"])
            start = tasks["containers:up"]
            stop = tasks["containers:down"]
            self.assertEqual(start["command"], "docker")
            self.assertEqual(stop["command"], "docker")
            self.assertEqual(start["args"][:-4], stop["args"][:-1])
            self.assertEqual(start["args"][-4:], ["up", "--build", "-d", "--wait"])
            self.assertEqual(stop["args"][-1], "down")
            self.assertEqual(start["dependsOn"], ["setup:env"])
            self.assertEqual(tasks["fullstack:host"]["dependsOn"], ["frontend", "backend"])

            setup = [sys.executable, str(target / "deployments/local/setup.py")]
            subprocess.run(setup, check=True, capture_output=True)
            env_path = target / "deployments/local/.env"
            env = env_path.read_bytes()
            subprocess.run(setup, check=True, capture_output=True)
            self.assertEqual(env_path.read_bytes(), env)
            self.assertEqual(env_path.stat().st_mode & 0o777, 0o600)
            subprocess.run(
                setup + ["--environment", "prod"], check=True, capture_output=True
            )
            prod = (target / "deployments/local/production-preview/.env").read_text()
            dev_name = next(
                line
                for line in env.decode().splitlines()
                if line.startswith("COMPOSE_PROJECT_NAME=")
            )
            prod_name = next(
                line
                for line in prod.splitlines()
                if line.startswith("COMPOSE_PROJECT_NAME=")
            )
            self.assertNotEqual(dev_name, prod_name)
            self.assertEqual(
                {path.name for path in target.iterdir()},
                {".vscode", "backend", "frontend", "docs", "deployments", "pipelines", ".gitignore"},
            )

            render_output = Path(directory) / "rendered"
            render = [
                sys.executable,
                str(target / "deployments/local/render_k8s.py"),
                "--backend-image",
                "registry.example/backend:r1",
                "--web-image",
                "registry.example/web:r1",
                "--domain",
                "app.example.com",
                "--namespace",
                "test-app",
                "--release",
                "r1",
                "--ingress-class",
                "nginx",
                "--output",
                str(render_output),
            ]
            subprocess.run(render, check=True, capture_output=True)
            manifests = [
                json.loads(path.read_text()) for path in render_output.glob("*.json")
            ]
            self.assertTrue(
                all(item["metadata"]["namespace"] == "test-app" for item in manifests)
            )
            job = next(item for item in manifests if item["kind"] == "Job")
            self.assertEqual(job["metadata"]["name"], "migrate-r1")
            self.assertEqual(
                job["spec"]["template"]["spec"]["containers"][0]["image"],
                "registry.example/backend:r1",
            )
            self.assertNotEqual(
                subprocess.run(render, capture_output=True).returncode, 0
            )
            other = render[:-1] + [
                str(Path(directory) / "missing-env"),
                "--environment",
                "other",
            ]
            self.assertNotEqual(
                subprocess.run(other, capture_output=True).returncode, 0
            )

            subprocess.run(["git", "init", "-q", str(target)], check=True)
            for relative in (
                "backend/app/main.py",
                "backend/uv.lock",
                "frontend/app/src/App.tsx",
                "frontend/app/.dockerignore",
                "deployments/local/.env.example",
                "deployments/prod/k8s/web-config.json",
                "deployments/dev/tf/main.tf",
                "pipelines/azure-pipelines.yml",
                ".vscode/tasks.json",
                "docs/README.md",
            ):
                self.assertEqual(
                    subprocess.run(
                        ["git", "check-ignore", "--no-index", relative],
                        cwd=target,
                        capture_output=True,
                    ).returncode,
                    1,
                    relative,
                )
            for relative in (
                "deployments/local/.env",
                "deployments/dev/tf/terraform.tfstate",
                "frontend/app/node_modules/x.js",
                ".venv/lib/example.py",
            ):
                self.assertEqual(
                    subprocess.run(
                        ["git", "check-ignore", "--no-index", relative],
                        cwd=target,
                        capture_output=True,
                    ).returncode,
                    0,
                    relative,
                )

    def test_optional_github_actions_and_copy_refusal(self):
        with tempfile.TemporaryDirectory(prefix="scaffold options ") as directory:
            target = Path(directory) / "project"
            created = subprocess.run(
                [sys.executable, str(SCRIPT), str(target), "--github-actions"],
                capture_output=True,
            )
            self.assertEqual(created.returncode, 0, created.stderr)
            self.assertTrue((target / ".github/workflows/ci.yml").is_file())
            sentinel = target / "my-work.txt"
            sentinel.write_text("preserve")
            retry = subprocess.run(
                [sys.executable, str(SCRIPT), str(target)], capture_output=True
            )
            self.assertNotEqual(retry.returncode, 0)
            self.assertEqual(sentinel.read_text(), "preserve")
            alias = Path(directory) / "alias"
            alias.symlink_to(target, target_is_directory=True)
            self.assertNotEqual(
                subprocess.run(
                    [sys.executable, str(SCRIPT), str(alias)], capture_output=True
                ).returncode,
                0,
            )


if __name__ == "__main__":
    unittest.main()
