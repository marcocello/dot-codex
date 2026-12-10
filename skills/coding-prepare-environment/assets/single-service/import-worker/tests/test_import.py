import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


COMPONENT = Path(__file__).resolve().parents[1]


class ImportTest(unittest.TestCase):
    def test_import_saves_items_and_preserves_a_prior_result_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "items.json"
            command = [sys.executable, str(COMPONENT / "src/import_worker.py")]
            fixture = COMPONENT / "tests/fixtures/items.csv"
            subprocess.run([*command, str(fixture), "--output", str(output)], check=True)
            expected = [{"name": "Pencil", "quantity": 3}, {"name": "Notebook", "quantity": 2}]
            self.assertEqual(json.loads(output.read_bytes()), expected)
            invalid = Path(directory) / "invalid.csv"
            invalid.write_text("name,quantity\nPencil,invalid\n")
            result = subprocess.run(
                [*command, str(invalid), "--output", str(output)], capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(json.loads(output.read_bytes()), expected)
