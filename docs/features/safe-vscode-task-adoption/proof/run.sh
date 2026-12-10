#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../../.."
exec python3 -m unittest discover -s skills/coding-prepare-environment/tests -p test_generate_tasks.py -v
