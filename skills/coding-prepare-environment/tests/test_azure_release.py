"""Exercise release ordering and fail-fast behavior with local fake cloud tools."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

STARTER = Path(__file__).resolve().parents[1] / "assets/react-fastapi"


class AzureReleaseTests(unittest.TestCase):
    def run_release(self, *, fail_migration=False, target="dev"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("az", "docker", "kubectl"):
                tool = root / name
                tool.write_text(
                    '#!/usr/bin/env bash\n'
                    'printf "%s %s\\n" "$(basename "$0")" "$*" >> "$CALL_LOG"\n'
                    'if [[ "$(basename "$0") $*" == "az acr show "* ]]; then echo registry.example.invalid; fi\n'
                    'if [[ "$(basename "$0") $*" == *" wait "* && "${FAIL_MIGRATION:-}" == 1 ]]; then exit 1; fi\n'
                )
                tool.chmod(0o755)
            log = root / "calls"
            env = dict(os.environ, PATH=f"{root}:{os.environ['PATH']}", CALL_LOG=str(log),
                       TARGET_ENV=target, REGISTRY_NAME="registry", RESOURCE_GROUP="rg", CLUSTER_NAME="cluster",
                       APP_NAMESPACE="app", APP_DOMAIN="app.example.com", INGRESS_CLASS="nginx", RELEASE_ID="42",
                       FAIL_MIGRATION="1" if fail_migration else "")
            result = subprocess.run(["bash", "pipelines/release.sh"], cwd=STARTER, env=env, text=True, capture_output=True)
            return result, log.read_text() if log.exists() else ""

    def test_release_orders_migration_before_application(self):
        for target in ("dev", "prod"):
            with self.subTest(target=target):
                result, calls = self.run_release(target=target)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertLess(calls.index("wait --for=condition=complete"), calls.index("backend-service.json"))
                self.assertLess(calls.index("backend-service.json"), calls.index("web-service.json"))
                self.assertLess(calls.index("web-service.json"), calls.index("ingress.json"))
                self.assertIn("registry.example.invalid/app/backend:r42", calls)

    def test_failed_migration_stops_rollout(self):
        result, calls = self.run_release(fail_migration=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("wait --for=condition=complete", calls)
        self.assertNotIn("backend-service.json", calls)
        self.assertNotIn("ingress.json", calls)

    def test_invalid_target_stops_before_external_tools(self):
        result, calls = self.run_release(target="other")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls, "")


if __name__ == "__main__":
    unittest.main()
