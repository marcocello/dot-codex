#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../../.."
exec python3 docs/features/runnable-layout-assets/proof/verify.py
