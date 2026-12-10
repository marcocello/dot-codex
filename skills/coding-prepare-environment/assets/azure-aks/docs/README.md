# Azure AKS infrastructure for the prod stage

`prod-infrastructure-aks/tf` defines a resource group and one AKS cluster. The cluster uses a system-assigned identity, Entra sign-in with Azure RBAC, and a public API restricted to your operator CIDR. The Free control plane tier still uses billable compute and networking. The system pool starts with two `Standard_D4s_v5` nodes.

`prod-infrastructure-containerregistry/` defines a separate resource group and Basic Azure Container Registry (ACR). Use it to provision a registry for AKS or other consumers. The registry uses authenticated pulls and has its admin account disabled.

## Configure and validate

Install Terraform and Git. From the project root, run:

```sh
git init
for root in prod-infrastructure-aks/tf prod-infrastructure-containerregistry; do
  terraform -chdir="$root" fmt -check -diff
  terraform -chdir="$root" init -backend=false -input=false
  terraform -chdir="$root" validate
done
```

These checks download the Terraform providers and validate both configurations without Azure credentials. Keep each root's generated `.terraform.lock.hcl` in Git.

## Create the state container

Use a state resource group separate from the AKS resource group. Follow the [state bootstrap guide](../prod-terraformstate/README.md) to create a private container in an account with a generated name, or use an existing approved container. Creating and using the storage account can incur Azure charges.

Set the target Azure subscription and enable Entra authentication for the backend before initializing Terraform.

```sh
az login
export ARM_SUBSCRIPTION_ID='<subscription-id>'
az account set --subscription "$ARM_SUBSCRIPTION_ID"
export ARM_USE_AZUREAD=true
export ARM_USE_CLI=true
```

Replace `REPLACE_STORAGE_ACCOUNT_NAME` in the [AKS backend](../prod-infrastructure-aks/tf/backend.tf) and the [registry backend](../prod-infrastructure-containerregistry/backend.tf) with the account name printed by `deploy.sh`. Both roots use the `prod-terraformstate-rg` resource group and `tfstate` container. The keys are `prod-infrastructure-aks` and `prod-infrastructure-containerregistry`. If you use another state store, match its settings and keep a distinct key per root.

Give the Terraform identity **Storage Blob Data Contributor** on the state container. Terraform uses Entra ID to read, write, and lock the blob. [AzureRM backend authentication](https://developer.hashicorp.com/terraform/language/backend/azurerm)

## Plan the container registry

Check the registry region in `prod-infrastructure-containerregistry/main.tf`. Initialize and plan this root first if AKS will pull images from the new registry.

```sh
terraform -chdir=prod-infrastructure-containerregistry init
terraform -chdir=prod-infrastructure-containerregistry plan -out=prod.tfplan
```

After you approve and apply the registry plan, use its `registry_name` and `resource_group_name` outputs in the AKS configuration. Use `login_server` in image references. The registry uses registry-wide Azure RBAC so AKS can use `AcrPull`. [ACR permissions modes](https://learn.microsoft.com/en-us/azure/aks/aks-service-permissions)

## Configure AKS access and integrations

The Terraform identity needs Azure permissions to create AKS and to create role assignments at each configured scope. To create the Entra group, it also needs permission to create and manage groups in the tenant.

Choose an Entra group for your operators. To use an existing security group, set `TF_VAR_admin_group_object_id` to its object ID. To create the group, leave that input unset and put the operator object IDs in `admin_group_member_object_ids` in [integrations.tf](../prod-infrastructure-aks/tf/integrations.tf). The group receives the Azure Kubernetes Service RBAC Cluster Admin and Cluster User roles on this cluster. If adopting the template into an existing cluster, review the [Azure RBAC migration guidance](https://learn.microsoft.com/en-us/azure/aks/entra-id-authorization) before changing its authorization mode.

Configure these optional settings in [integrations.tf](../prod-infrastructure-aks/tf/integrations.tf).

| Setting | Configuration and effect |
| --- | --- |
| `containerregistry` | Set `{ name = "<registry-name>", resource_group_name = "<registry-rg>" }` for a registry in the subscription. AKS grants its kubelet identity `AcrPull` on that registry. Use a registry with registry-wide RBAC for this grant. |
| `grant_control_plane_cluster_admin` and `grant_control_plane_contributor` | Enable the grants your deployment requires. They give the control-plane identity cluster administration on the AKS resource and Contributor on its resource group, respectively. |
| `enable_legacy_web_app_routing` and `dns_zones` | For legacy NGINX routing, set the flag and list zones such as `{ public = { name = "example.com", resource_group_name = "<dns-rg>" } }`. Keep public zones in the same resource group. The routing identity receives DNS Zone Contributor on each zone. Microsoft ended critical patch support for the legacy add-on in November 2026. [AKS routing guidance](https://learn.microsoft.com/en-us/azure/aks/app-routing) |
| `key_vault` | Set `{ name = "<vault-name>", resource_group_name = "<vault-rg>", rbac_enabled = true }` for an existing vault. Use `false` for a vault that uses access policies. This enables CSI secret rotation and gives its identity read access. If legacy routing is enabled, its identity also gets read access to TLS certificates. Configure workloads with a SecretProviderClass or the routing certificate annotation. [Key Vault CSI access](https://learn.microsoft.com/en-us/azure/aks/csi-secrets-store-identity-access) |

Use the selected subscription for the registry, DNS, and vault lookups. Keep the Key Vault authorization mode and Terraform ownership consistent with the root that manages it. For a vault using access policies, manage the AKS entries through this root and avoid managing the same access policies inline on the vault.

## Plan and provision AKS

Check the project name and region in `prod-infrastructure-aks/tf/main.tf`. Confirm that the region and subscription support the VM size and have enough vCPU quota. Supply your network's public IPv4 CIDR. For one egress IP, use that IP with `/32`.

```sh
export TF_VAR_operator_cidr='<public-ipv4-cidr>'

terraform -chdir=prod-infrastructure-aks/tf init
terraform -chdir=prod-infrastructure-aks/tf plan -out=prod.tfplan
```

If this root already has local state, keep a secure backup, verify the destination key, and add `-migrate-state` to the same `init` command. Review the migration prompt before continuing. For an existing remote root, preserve its backend and state key unless you intend to migrate them.

Review the target subscription and plan before you provision. The plan should create the resource group, AKS cluster, admin role assignments, and any selected integration grants. When you are ready to create them, run:

```sh
terraform -chdir=prod-infrastructure-aks/tf apply prod.tfplan
```

Install `kubectl` and `kubelogin` to check the cluster. Run these commands from the allowed network:

```sh
az aks get-credentials \
  --subscription "$ARM_SUBSCRIPTION_ID" \
  --resource-group "$(terraform -chdir=prod-infrastructure-aks/tf output -raw resource_group_name)" \
  --name "$(terraform -chdir=prod-infrastructure-aks/tf output -raw cluster_name)"
kubectl get nodes
```

To remove the cluster and its resource group, use `terraform -chdir=prod-infrastructure-aks/tf destroy` with the same subscription and inputs. Review the destroy plan before you approve it.
