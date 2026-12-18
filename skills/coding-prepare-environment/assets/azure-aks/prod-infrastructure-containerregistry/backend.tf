terraform {
  backend "azurerm" {
    resource_group_name  = "prod-terraformstate-rg"
    storage_account_name = "REPLACE_STORAGE_ACCOUNT_NAME" # Add the account name printed by deploy.sh.
    container_name       = "tfstate"
    use_azuread_auth     = true
    use_cli              = true
    key                  = "prod-infrastructure-containerregistry"
  }
}
