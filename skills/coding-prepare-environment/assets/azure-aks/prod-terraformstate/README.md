# Terraform state storage

You can run this folder on its own with Azure CLI and OpenSSL. The script creates the `prod-terraformstate-rg` resource group in East US, a storage account, and the private `tfstate` blob container. The Azure CLI identity needs Azure Resource Manager permissions to check and create these resources in the selected subscription. Container creation uses the Azure CLI sign-in and requires no storage account key. [Azure CLI container commands](https://learn.microsoft.com/en-us/cli/azure/storage/container-rm)

```sh
az login
az account set --subscription '<subscription-id>'
bash prod-terraformstate/deploy.sh
```

Azure storage account names must use 3–24 lowercase letters or digits and be globally unique. The script checks availability before creating an account named `prodtfstate` followed by 12 random lowercase hex characters. [Azure storage account naming limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/troubleshooting/error-storage-account-name)

Rerun the script in the same subscription to reuse the account and create any missing resources. It finds the account by name in the resource group, even from a fresh copy. If the group contains multiple matching accounts, the script stops. Run the initial setup once per subscription before starting any parallel jobs that depend on the container.

Use the printed `TF_STATE_ACCOUNT` value when you configure your Terraform backend. In the AKS starter, enter it in `prod-infrastructure-aks/tf/backend.tf`. Give the Terraform identity **Storage Blob Data Contributor** on the container for Entra ID access.
