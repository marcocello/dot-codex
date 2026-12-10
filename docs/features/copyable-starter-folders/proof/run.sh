#!/usr/bin/env bash
set -euo pipefail

repo=$(cd "$(dirname "$0")/../../../.." && pwd)
skills="$repo/skills"
prepare="$skills/coding-prepare-environment"
temp_dir=$(mktemp -d)
trap 'rm -rf "$temp_dir"' EXIT

copy_template() {
  local template=$1 project=$2
  mkdir "$project" && cp -R "$template/." "$project/"
}

check_template() {
  local layout=$1 template=$2
  local project="$temp_dir/$layout direct copy"
  local legacy="$temp_dir/$layout legacy copy"

  copy_template "$template" "$project"
  python3 "$prepare/scripts/scaffold.py" "$legacy" --layout "$layout"
  diff -r "$template" "$project"
  diff -r "$legacy" "$project"
  test -s "$project/.gitignore"
  test -s "$project/.vscode/tasks.json"
  test -s "$project/docs/README.md"
  printf 'preserve this file\n' > "$project/docs/README.md"
  if copy_template "$template" "$project" 2>/dev/null; then
    echo "Copy accepted an existing destination for $layout" >&2
    exit 1
  fi
  test "$(cat "$project/docs/README.md")" = 'preserve this file'
  cp "$template/docs/README.md" "$project/docs/README.md"
  printf 'Direct copy verified for %s\n' "$layout"
}

check_template web-api "$prepare/assets/react-fastapi"
check_template fastapi "$skills/coding-python-backend/assets/fastapi"
check_template react-vite "$skills/coding-frontend/assets/react-vite"
check_template single-service "$prepare/assets/single-service"
check_template mixed-components "$prepare/assets/mixed-components"

project="$temp_dir/web-api direct copy"
workflow_path=.github/workflows/ci.yml
test ! -e "$project/$workflow_path"
mkdir -p "$project/.github/workflows"
cp -n "$prepare/assets/ci/github-actions/web-api/ci.yml" "$project/$workflow_path"
python3 "$prepare/scripts/scaffold.py" "$temp_dir/web-api legacy CI" --layout web-api --github-actions
diff -r "$project" "$temp_dir/web-api legacy CI"
git init -q "$project"
git -C "$project" add "$workflow_path"
git -C "$project" ls-files --error-unmatch "$workflow_path"
