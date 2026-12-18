#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../../.."
assets=skills/coding-infrastructure-delivery/assets
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
for provider in azure digitalocean gitlab; do
  target="$temp/$provider"
  mkdir "$target"
  if [[ "$provider" != gitlab ]]; then cp "$assets/terraform/$provider-root/"*.tf "$target/"; fi
  cp "$assets/terraform/$provider/"*.tf "$target/"
  if [[ "$provider" == azure ]]; then cp "$assets/examples/delivery.tf" "$target/"; fi
  if [[ -f "$target/main.tf" ]]; then
    sed -e s/REPLACE_STAGE/dev/g -e s/REPLACE_PROJECT/sample/g -e s/REPLACE_LOCATION/westeurope/g -e s/REPLACE_REGION_SLUG/ams3/g -e s/REPLACE_OWNER_SLUG/platform/g -e s/REPLACE_OWNER/platform/g "$target/main.tf" > "$temp/main.tf"
    mv "$temp/main.tf" "$target/main.tf"
  fi
  terraform -chdir="$target" fmt -check
  terraform -chdir="$target" init -backend=false -input=false -no-color
  terraform -chdir="$target" validate -no-color
done
python3 docs/features/composable-delivery/proof/journey.py
consumer="$temp/consumer"
mkdir -p "$consumer/tests"
cp "$assets/terraform/azure-root/providers.tf" "$assets/terraform/azure/existing.tf" "$assets/examples/delivery.tf" "$consumer/"
cp "$assets/examples/target.json" "$consumer/expected.json"
cp docs/features/composable-delivery/proof/consumer.tftest.hcl "$consumer/tests/"
terraform -chdir="$consumer" init -backend=false -input=false -no-color
terraform -chdir="$consumer" test -no-color
