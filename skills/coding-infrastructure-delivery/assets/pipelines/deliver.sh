#!/usr/bin/env bash
# Run only from an approved manual release job with scoped credentials.
set -euo pipefail
stage=${1:?environment}
branch=${2:?branch}
revision=${3:?revision}
[[ "$stage" =~ ^[a-z][a-z0-9-]*$ ]]
case "${ASSEMBLY:-base}" in base|extended|public) ;; *) exit 1 ;; esac
directory="deployments/$stage"
target="$directory/target.json"
test -n "$branch"
test "$(jq -er .branch "$target")" = "$branch"
: "${SMOKE_URL:?approved health endpoint}"
args=(--target "$target" --branch "$branch" --directory "$directory/k8s/${ASSEMBLY:-base}")
if [[ -n "${PLATFORM_OUTPUT:-}" ]]; then args+=(--platform "$PLATFORM_OUTPUT"); fi
# Check wiring before publishing, then repeat against the actual digest.
repo=$(jq -er '.registry + "/" + .repository' "$target")
python3 pipelines/release.py "${args[@]}" --check-context --smoke "$SMOKE_URL" --image "$repo@sha256:$(printf '%064d' 0)"
image=$(bash pipelines/build.sh "$target" "$revision")
python3 pipelines/release.py "${args[@]}" --image "$image" --apply --smoke "$SMOKE_URL"
