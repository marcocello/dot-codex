#!/usr/bin/env bash
set -euo pipefail
chart=skills/coding-infrastructure-delivery/assets/kubernetes/helm
image="registry.example.invalid/orders/api@sha256:$(printf '%064d' 1)"
helm lint "$chart" --set-string image="$image"
if helm template orders "$chart" --set-string image=orders:latest >/dev/null 2>&1; then
  echo 'Mutable image unexpectedly rendered' >&2
  exit 1
fi
helm template orders "$chart" --set-string image="$image" | python3 -c '
import sys, yaml
docs = {obj["kind"]:obj for obj in yaml.safe_load_all(sys.stdin)}
pod = docs["Deployment"]["spec"]["template"]
assert docs["Service"]["spec"]["selector"] == pod["metadata"]["labels"]
assert pod["spec"]["containers"][0]["image"] == sys.argv[1]
print("PASS: Helm service, selectors and immutable release")
' "$image"
