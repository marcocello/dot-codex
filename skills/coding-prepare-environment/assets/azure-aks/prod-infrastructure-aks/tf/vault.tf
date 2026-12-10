
resource "azurerm_role_assignment" "vault_admin" {
  scope                 = azurerm_resource_group.this.id
  role_definition_name  = "Contributor"
  principal_id          = azuread_group.cluster_admins.object_id
}


resource "azurerm_key_vault" "this" {
  name                = join("", [local.prefix_cut, "vault"])
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tenant_id           = data.azurerm_client_config.this.tenant_id
  sku_name            = "standard"
}


resource "azurerm_key_vault_access_policy" "apim_said" {
  key_vault_id       = azurerm_key_vault.this.id
  
  tenant_id    = data.azurerm_client_config.this.tenant_id
  object_id    = azurerm_kubernetes_cluster.this.identity[0].principal_id
  
  secret_permissions = [
    "Get",
    "Set",
    "Delete",
    "List",
    "Purge",
    "Recover",
    "Backup",
    "Restore"
  ]

  key_permissions = [
    "Backup",
    "Create",
    "Decrypt",
    "Delete",
    "Encrypt",
    "Get",
    "Import",
    "List",
    "Purge",
    "Recover",
    "Restore",
    "Sign",
    "UnwrapKey",
    "Update",
    "Verify",
    "WrapKey"
  ]

  certificate_permissions = [
      "Backup", 
      "Create", 
      "Delete", 
      "DeleteIssuers", 
      "Get", 
      "GetIssuers", 
      "Import", 
      "List", 
      "ListIssuers", 
      "ManageContacts", 
      "ManageIssuers", 
      "Purge", 
      "Recover", 
      "Restore", 
      "SetIssuers",
      "Update"
  ]
}


resource "null_resource" "previous" {}

resource "time_sleep" "wait_60_seconds" {
  depends_on = [azurerm_key_vault.this]

  create_duration = "60s"
}

resource "azurerm_key_vault_access_policy" "techteam" {
  key_vault_id       = azurerm_key_vault.this.id
  object_id          = azuread_group.cluster_admins.object_id
  tenant_id          = data.azurerm_client_config.this.tenant_id
    secret_permissions = [
      "Get",
      "Set",
      "Delete",
      "List",
      "Purge",
      "Recover",
      "Backup",
      "Restore"
    ]

    key_permissions = [
      "Backup",
      "Create",
      "Decrypt",
      "Delete",
      "Encrypt",
      "Get",
      "Import",
      "List",
      "Purge",
      "Recover",
      "Restore",
      "Sign",
      "UnwrapKey",
      "Update",
      "Verify",
      "WrapKey"
    ]

    certificate_permissions = [
        "Backup", 
        "Create", 
        "Delete", 
        "DeleteIssuers", 
        "Get", 
        "GetIssuers", 
        "Import", 
        "List", 
        "ListIssuers", 
        "ManageContacts", 
        "ManageIssuers", 
        "Purge", 
        "Recover", 
        "Restore", 
        "SetIssuers",
        "Update"
    ]
}