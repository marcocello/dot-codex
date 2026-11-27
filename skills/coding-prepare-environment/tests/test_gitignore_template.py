"""Verify the documented template using Git's actual ignore semantics."""
from pathlib import Path
import subprocess
import tempfile
import unittest


REFERENCE = Path(__file__).resolve().parents[1] / "assets/gitignore.template"


class GitignoreTemplateTests(unittest.TestCase):
    def test_nested_sources_and_runtime_artifacts(self):
        template = REFERENCE.read_text()
        visible = [".gitignore", "docs/README.md", "backend/main.py"]
        ignored = [
            "backend/package.json", "deployments/dev/.env",
            "backend/node_modules/pkg/module.py", ".venv/lib/module.py",
            "frontend/app/dist/README.md", "frontend/app/.next/server/page.py",
            "backend/__pycache__/module.py", "coverage/README.md",
        ]
        with tempfile.TemporaryDirectory(prefix="ignore-template-") as directory:
            subprocess.run(["git", "init", "-q", directory], check=True)
            (Path(directory) / ".gitignore").write_text(template)
            for paths, expected in [(visible, 1), (ignored, 0)]:
                for path in paths:
                    with self.subTest(path=path):
                        result = subprocess.run(
                            ["git", "-C", directory, "check-ignore", "--no-index", "-q", path],
                            capture_output=True, text=True,
                        )
                        self.assertEqual(result.returncode, expected, result.stderr)


if __name__ == "__main__":
    unittest.main()
