#!/bin/bash
set -euo pipefail

# https://learn.microsoft.com/en-us/azure/developer/terraform/store-state-in-azure-storage?tabs=azure-cli

RESOURCE_GROUP_NAME=prod-terraformstate-rg
CONTAINER_NAME=tfstate
subscription=$(az account show --query id --output tsv)
: "${subscription:?Select an Azure CLI subscription}"
target=(--subscription "$subscription")

group_exists=$(az group exists --name "$RESOURCE_GROUP_NAME" "${target[@]}" --output tsv)
if [[ "$group_exists" == [Ff]alse ]]; then
  az group create --name "$RESOURCE_GROUP_NAME" --location eastus "${target[@]}" --output none
elif [[ "$group_exists" != [Tt]rue ]]; then
  echo "Could not determine whether the $RESOURCE_GROUP_NAME resource group exists." >&2
  exit 1
fi

accounts=$(az storage account list --resource-group "$RESOURCE_GROUP_NAME" "${target[@]}" \
  --query '[].name' --output tsv)
STORAGE_ACCOUNT_NAME=
while IFS= read -r account; do
  [[ "$account" =~ ^prodtfstate[0-9a-f]{12}$ ]] || continue
  if [[ -n "$STORAGE_ACCOUNT_NAME" ]]; then
    echo "Multiple state storage accounts in $RESOURCE_GROUP_NAME. Expected one prodtfstate account." >&2
    exit 1
  fi
  STORAGE_ACCOUNT_NAME=$account
done <<< "$accounts"

if [[ -z "$STORAGE_ACCOUNT_NAME" ]]; then
  STORAGE_ACCOUNT_NAME="prodtfstate$(openssl rand -hex 6)"
  available=$(az storage account check-name --name "$STORAGE_ACCOUNT_NAME" "${target[@]}" \
    --query 'to_string(nameAvailable)' --output tsv)
  if [[ "$available" != true ]]; then
    echo "The generated storage account name is unavailable. Run deploy.sh again to choose a new one." >&2
    exit 1
  fi
  az storage account create --resource-group "$RESOURCE_GROUP_NAME" --name "$STORAGE_ACCOUNT_NAME" \
    --sku Standard_LRS --encryption-services blob "${target[@]}" --output none
fi

container_target=(--name "$CONTAINER_NAME" --storage-account "$STORAGE_ACCOUNT_NAME"
  --resource-group "$RESOURCE_GROUP_NAME" "${target[@]}")
container_exists=$(az storage container-rm exists "${container_target[@]}" --output tsv)
if [[ "$container_exists" == [Ff]alse ]]; then
  az storage container-rm create "${container_target[@]}" --public-access off --output none
elif [[ "$container_exists" != [Tt]rue ]]; then
  echo "Could not determine whether the $CONTAINER_NAME container exists." >&2
  exit 1
fi

printf 'TF_STATE_ACCOUNT=%s\n' "$STORAGE_ACCOUNT_NAME"
