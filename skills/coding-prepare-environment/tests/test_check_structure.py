"""Exercise layout findings and explicit repository exceptions."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECKER = Path(__file__).resolve().parents[1] / "scripts/check_structure.py"


class StructureCheckTests(unittest.TestCase):
    def run_check(self, root, *options):
        return subprocess.run([sys.executable, str(CHECKER), str(root), *options], text=True, capture_output=True)

    def test_findings_and_explicit_exceptions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("local", "dev/tf", "dev/k8s", "prod/tf", "prod/k8s"):
                (root / "deployments" / name).mkdir(parents=True, exist_ok=True)
            for env in ("dev", "prod"):
                (root / "deployments" / env / "tf/main.tf").write_text('terraform {}\n')
                (root / "deployments" / env / "k8s/service.yaml").write_text('kind: Service\n')
            self.assertEqual(self.run_check(root).returncode, 0)
            (root / "deployments/dev/compose.yaml").write_text('services: {}\n')
            (root / "surprise.txt").write_text('data')
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unexpected deployments/dev entry: compose.yaml", result.stdout)
            self.assertIn("root entry needs ownership review: surprise.txt", result.stdout)
            (root / "deployments/dev/compose.yaml").unlink()
            self.assertEqual(self.run_check(root, "--allow-root", "surprise.txt").returncode, 0)
            (root / "deployments/prod/tf/main.tf").unlink()
            self.assertIn("no Terraform configuration", self.run_check(root).stdout)

    def test_missing_and_additional_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_check(Path(tmp), "--environment", "staging")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing deployments/", result.stdout)
            self.assertNotEqual(self.run_check(Path(tmp), "--environment", "../bad").returncode, 0)


if __name__ == "__main__":
    unittest.main()
