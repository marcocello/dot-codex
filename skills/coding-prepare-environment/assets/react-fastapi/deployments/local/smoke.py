#!/usr/bin/env python3
"""Check a disposable running starter through its public HTTP endpoint."""
from __future__ import annotations

import argparse
import json
import subprocess
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def compose_url() -> str:
    address = subprocess.check_output(
        [
            "docker", "compose", "--env-file", "deployments/local/.env",
            "-f", "deployments/local/compose.base.yaml", "-f", "deployments/local/compose.yaml",
            "port", "web", "80",
        ],
        cwd=Path(__file__).resolve().parents[2],
        text=True,
        timeout=10,
    )
    port = int(address.strip().rsplit(":", 1)[-1])
    return f"http://127.0.0.1:{port}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_url", nargs="?", help="Override the running development Compose URL")
    args = parser.parse_args()
    try:
        base = (args.base_url or compose_url()).rstrip("/")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.error(f"Cannot resolve the web port. Start the development stack or supply a URL. {error}")

    def request(path: str, data: dict | None = None) -> tuple[int, bytes]:
        req = Request(base + path, data=json.dumps(data).encode() if data is not None else None,
                      headers={"Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=15) as response:
                return response.status, response.read()
        except HTTPError as error:
            return error.code, error.read()

    status, body = request("/")
    assert status == 200 and b'id="root"' in body, "frontend is unavailable"
    for path in ("/api/health", "/api/ready"):
        assert request(path)[0] == 200, f"{path} is unavailable"
    text = f"Smoke check {uuid.uuid4()}"
    status, body = request("/api/notes", {"text": text})
    assert status == 201, f"create failed: {status}"
    saved = json.loads(body)
    assert saved["text"] == text
    status, body = request("/api/notes")
    assert status == 200 and saved in json.loads(body), "saved note was not read back"
    for invalid in ("   ", "x" * 501):
        assert request("/api/notes", {"text": invalid})[0] == 422, "invalid note accepted"
    assert request("/api/does-not-exist")[0] == 404, "API fallback incorrectly served the SPA"
    print("PASS: frontend, readiness, save/read-back, validation, and API routing")


if __name__ == "__main__":
    main()
