resource "azuread_group" "cluster_admins" {
  display_name     = upper(join("-", [local.prefix, "aksclusteradmin"]))
  owners           = [data.azuread_client_config.this.object_id]
  security_enabled = true
}

resource "azurerm_role_assignment" "cluster_admins" {
  scope                 = azurerm_resource_group.this.id
  role_definition_name  = "Azure Kubernetes Service RBAC Cluster Admin"
  principal_id          = azuread_group.cluster_admins.object_id
}


data "azurerm_container_registry" "this" {
    name                = local.containerregistry.name
    resource_group_name = local.containerregistry.rg
}

resource "azurerm_role_assignment" "acrpull_role" {
  scope                            = data.azurerm_container_registry.this.id
  role_definition_name             = "AcrPull"
  principal_id                     = azurerm_kubernetes_cluster.this.kubelet_identity[0].object_id
  skip_service_principal_aad_check = true

  depends_on = [
    azurerm_kubernetes_cluster.this
  ]
}

resource "azurerm_role_assignment" "k8s_sp_cluster_admin" {
  scope                            = azurerm_resource_group.this.id
  role_definition_name             = "Azure Kubernetes Service RBAC Cluster Admin"
  principal_id                     = azurerm_kubernetes_cluster.this.identity[0].principal_id
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "k8s_sp_contributor" {
  scope                            = azurerm_resource_group.this.id
  role_definition_name             = "Contributor"
  principal_id                     = azurerm_kubernetes_cluster.this.identity[0].principal_id
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "dns" {
  for_each = local.dns_zones
  scope                            = data.azurerm_dns_zone.these[each.key].id
  role_definition_name             = "Contributor"
  principal_id                     = azurerm_kubernetes_cluster.this.web_app_routing[0].web_app_routing_identity[0].object_id
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "keyvault" {
  scope                            = azurerm_key_vault.this.id
  role_definition_name             = "Contributor"
  principal_id                     = azurerm_kubernetes_cluster.this.key_vault_secrets_provider[0].secret_identity[0].object_id
  skip_service_principal_aad_check = true
}

resource "azurerm_key_vault_access_policy" "keyvault" {
  key_vault_id       = azurerm_key_vault.this.id
  
  tenant_id    = data.azurerm_client_config.this.tenant_id
  object_id    = azurerm_kubernetes_cluster.this.key_vault_secrets_provider[0].secret_identity[0].object_id
  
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


resource "azurerm_key_vault_access_policy" "webapprouting" {
  key_vault_id       = azurerm_key_vault.this.id
  
  tenant_id    = data.azurerm_client_config.this.tenant_id
  object_id    = azurerm_kubernetes_cluster.this.web_app_routing[0].web_app_routing_identity[0].object_id
  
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
