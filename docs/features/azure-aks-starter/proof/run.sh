#!/usr/bin/env bash
set -euo pipefail

repo=$(cd "$(dirname "$0")/../../../.." && pwd)
temp_dir=$(mktemp -d)
trap 'rm -rf "$temp_dir"' EXIT
project="$temp_dir/new infrastructure"
tf_dir="$project/prod-infrastructure-aks/tf"
registry_dir="$project/prod-infrastructure-containerregistry"
template="$repo/skills/coding-prepare-environment/assets/azure-aks"

copy_template() {
  mkdir "$project" && cp -R "$template/." "$project/"
}

copy_template
diff -r "$template" "$project"
test -s "$project/docs/README.md"
printf 'preserve this file\n' > "$project/docs/README.md"
if copy_template > "$temp_dir/overwrite.log" 2>&1; then
  echo "Template copy accepted an existing destination" >&2
  exit 1
fi
test "$(cat "$project/docs/README.md")" = 'preserve this file'
grep -q 'backend "azurerm"' "$tf_dir/backend.tf"
grep -Eq 'resource_group_name[[:space:]]*=[[:space:]]*"prod-terraformstate-rg"' "$tf_dir/backend.tf"
grep -Eq 'storage_account_name[[:space:]]*=[[:space:]]*"REPLACE_STORAGE_ACCOUNT_NAME"' "$tf_dir/backend.tf"
grep -Eq 'container_name[[:space:]]*=[[:space:]]*"tfstate"' "$tf_dir/backend.tf"
grep -Eq 'key[[:space:]]*=[[:space:]]*"prod-infrastructure-aks"' "$tf_dir/backend.tf"
grep -Eq 'key[[:space:]]*=[[:space:]]*"prod-infrastructure-containerregistry"' "$registry_dir/backend.tf"
diff <(sed '/key[[:space:]]*=/d' "$tf_dir/backend.tf") <(sed '/key[[:space:]]*=/d' "$registry_dir/backend.tf")
state_dir="$project/prod-terraformstate"
test "$(ls -A "$state_dir")" = "$(printf 'README.md\ndeploy.sh')"
standalone="$temp_dir/standalone bootstrap"
cp -R "$state_dir" "$standalone"
deploy="$standalone/deploy.sh"
test -x "$deploy"
bash -n "$deploy"
mkdir "$temp_dir/bin"
cat > "$temp_dir/bin/az" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail

case "$1 $2 ${3:-}" in
  account\ show\ *) printf 'fixture-subscription\n'; exit ;;
esac
[[ " $* " == *" --subscription fixture-subscription "* ]]
case "$1 $2 ${3:-}" in
  'storage account check-name') printf 'true\n' ;;
  group\ exists\ *)
    if [[ -f "$AZ_CALLS.group" ]]; then printf 'true\n'; else printf 'false\n'; fi ;;
  group\ create\ *)
    [[ " $* " == *" --name prod-terraformstate-rg --location eastus "* ]]
    touch "$AZ_CALLS.group"
    printf 'group create\n' >> "$AZ_CALLS" ;;
  'storage account list')
    [[ -f "$AZ_CALLS.group" && " $* " == *" --resource-group prod-terraformstate-rg --subscription "* ]]
    printf 'unrelatedaccount\n'
    if [[ -f "$AZ_CALLS.account" ]]; then cat "$AZ_CALLS.account"; fi
    if [[ "${AZ_MULTIPLE_ACCOUNTS:-}" == yes ]]; then printf 'prodtfstate0123456789ab\n'; fi ;;
  'storage account create')
    [[ "$7" =~ ^prodtfstate[0-9a-f]{12}$ ]]
    [[ " $* " == *" --sku Standard_LRS --encryption-services blob "* ]]
    printf '%s\n' "$7" > "$AZ_CALLS.account"
    printf 'storage account create\n' >> "$AZ_CALLS" ;;
  storage\ container\ *)
    echo 'Fixture denies access to the Blob data plane' >&2
    exit 43 ;;
  'storage container-rm exists')
    [[ " $* " == *" --name tfstate --storage-account $(cat "$AZ_CALLS.account") --resource-group prod-terraformstate-rg "* ]]
    [[ " $* " == *" --output tsv "* && " $* " != *" --query "* ]]
    if [[ -f "$AZ_CALLS.container" ]]; then printf 'True\n'; else printf 'False\n'; fi ;;
  'storage container-rm create')
    [[ " $* " == *" --name tfstate --storage-account $(cat "$AZ_CALLS.account") --resource-group prod-terraformstate-rg "* ]]
    [[ " $* " == *" --public-access off "* ]]
    printf 'storage container-rm create\n' >> "$AZ_CALLS"
    if [[ "${AZ_CONTAINER_FAIL:-}" == yes ]]; then exit 45; fi
    touch "$AZ_CALLS.container" ;;
  *) exit 99 ;;
esac
STUB
chmod +x "$temp_dir/bin/az"
(
  export PATH="$temp_dir/bin:$PATH" AZ_CALLS="$temp_dir/az-calls"
  status=0
  AZ_CONTAINER_FAIL=yes bash "$deploy" > "$temp_dir/failed-output" || status=$?
  if [[ "$status" != 45 ]]; then
    echo "Expected failure from the container create step, got exit status $status" >&2
    exit 1
  fi
  test ! -s "$temp_dir/failed-output"
  account=$(cat "$AZ_CALLS.account")
  test ! -f "$AZ_CALLS.container"
  result=$(bash "$deploy")
  test "$result" = "TF_STATE_ACCOUNT=$account"
  test -f "$AZ_CALLS.container"
  test "$(bash "$deploy")" = "$result"
  printf '%s\n' 'group create' 'storage account create' 'storage container-rm create' 'storage container-rm create' > "$temp_dir/expected-calls"
  cmp "$temp_dir/expected-calls" "$AZ_CALLS"
  fresh="$temp_dir/fresh bootstrap"
  cp -R "$state_dir" "$fresh"
  test "$(bash "$fresh/deploy.sh")" = "$result"
  cmp "$temp_dir/expected-calls" "$AZ_CALLS"
  if AZ_MULTIPLE_ACCOUNTS=yes bash "$deploy" > "$temp_dir/ambiguous-account" 2>&1; then
    echo "Bootstrap accepted multiple matching storage accounts" >&2
    exit 1
  fi
  grep -q 'Multiple state storage accounts' "$temp_dir/ambiguous-account"
  cmp "$temp_dir/expected-calls" "$AZ_CALLS"
  diff -r "$state_dir" "$standalone"

  AZ_CALLS="$temp_dir/clean-az-calls"
  result=$(bash "$fresh/deploy.sh")
  test "$result" = "TF_STATE_ACCOUNT=$(cat "$AZ_CALLS.account")"
  test -f "$AZ_CALLS.container"
  printf '%s\n' 'group create' 'storage account create' 'storage container-rm create' > "$temp_dir/clean-expected-calls"
  cmp "$temp_dir/clean-expected-calls" "$AZ_CALLS"
)

proof_dir="$repo/docs/features/azure-aks-starter/proof"
for root in "$tf_dir" "$registry_dir"; do
  terraform -chdir="$root" fmt -check -diff
  terraform -chdir="$root" init -backend=false -input=false -no-color
  terraform -chdir="$root" validate -no-color
  mkdir "$root/tests"
done
cp "$proof_dir/starter.tftest.hcl" "$tf_dir/tests/"
cp "$proof_dir/registry.tftest.hcl" "$registry_dir/tests/"
terraform -chdir="$tf_dir" test -no-color
terraform -chdir="$registry_dir" test -no-color

sed '/^resource "azurerm_kubernetes_cluster"/,$d' "$proof_dir/integrations_override.tf" > "$tf_dir/integrations_override.tf"
terraform -chdir="$tf_dir" validate -no-color
cp "$proof_dir/integrations_override.tf" "$tf_dir/"
cp "$proof_dir/integrations.tftest.hcl" "$tf_dir/tests/"
terraform -chdir="$tf_dir" test -no-color -filter=tests/integrations.tftest.hcl
sed 's/rbac_enabled *=[[:space:]]*true/rbac_enabled = false/' "$proof_dir/integrations_override.tf" > "$tf_dir/integrations_override.tf"
sed 's/rbac_authorization_enabled *= true/rbac_authorization_enabled = false/' "$proof_dir/integrations.tftest.hcl" > "$tf_dir/tests/integrations.tftest.hcl"
terraform -chdir="$tf_dir" test -no-color -filter=tests/integrations.tftest.hcl
rm "$tf_dir/integrations_override.tf"

git init -q "$project"
git -C "$project" add .
git -C "$project" ls-files --error-unmatch prod-infrastructure-aks/tf/aks.tf prod-infrastructure-aks/tf/.terraform.lock.hcl \
  prod-infrastructure-aks/tf/backend.tf prod-terraformstate/README.md prod-terraformstate/deploy.sh \
  prod-infrastructure-containerregistry/backend.tf prod-infrastructure-containerregistry/registry.tf \
  prod-infrastructure-containerregistry/.terraform.lock.hcl
for artifact in .state-storage-account .terraform/provider terraform.tfstate terraform.tfstate.backup aks.tfplan local.tfvars dev.tfvars.json custom_override.tf; do
  git -C "$project" check-ignore "prod-infrastructure-aks/tf/$artifact"
  git -C "$project" check-ignore "prod-infrastructure-containerregistry/$artifact"
done
