#!/usr/bin/env bash
# Requires a pre-authenticated, isolated Buildx runner. Emit only the immutable reference.
set -euo pipefail
target=${1:?target JSON}
revision=${2:?source revision}
[[ "$revision" =~ ^[0-9a-f]{40,64}$ ]]
repo=$(jq -er '.registry + "/" + .repository' "$target")
[[ "$repo" =~ ^[a-z0-9.-]+(:[0-9]+)?(/[a-z0-9][a-z0-9._-]*)+$ ]]
metadata=$(mktemp)
trap 'rm -f "$metadata"' EXIT
docker buildx build --file "${DOCKERFILE:-Dockerfile}" --tag "$repo:$revision" \
  --metadata-file "$metadata" --push "${BUILD_CONTEXT:-.}" >&2
digest=$(jq -er '."containerimage.digest" | select(test("^sha256:[0-9a-f]{64}$"))' "$metadata")
printf '%s@%s\n' "$repo" "$digest"
