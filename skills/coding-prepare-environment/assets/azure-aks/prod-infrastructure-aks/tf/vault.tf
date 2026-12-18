data "azurerm_key_vault" "this" {
  for_each            = local.key_vault == null ? {} : { selected = local.key_vault }
  name                = each.value.name
  resource_group_name = each.value.resource_group_name
  lifecycle {
    postcondition {
      condition     = self.rbac_authorization_enabled == each.value.rbac_enabled
      error_message = "Verify the existing vault authorization model."
    }
  }
}
locals {
  vault_roles = local.key_vault == null ? {} : merge({
    csi = {
      principal = azurerm_kubernetes_cluster.this.key_vault_secrets_provider[0].secret_identity[0].object_id
      role      = "Key Vault Secrets User"
    }
    }, local.enable_legacy_web_app_routing ? {
    routing = {
      principal = azurerm_kubernetes_cluster.this.web_app_routing[0].web_app_routing_identity[0].object_id
      role      = "Key Vault Certificate User"
    }
  } : {})
}
resource "azurerm_role_assignment" "keyvault" {
  for_each             = { for k, v in local.vault_roles : k => v if try(local.key_vault.rbac_enabled, false) }
  scope                = data.azurerm_key_vault.this["selected"].id
  principal_id         = each.value.principal
  role_definition_name = each.value.role
}
resource "azurerm_key_vault_access_policy" "keyvault" {
  for_each                = { for k, v in local.vault_roles : k => v if !try(local.key_vault.rbac_enabled, false) }
  key_vault_id            = data.azurerm_key_vault.this["selected"].id
  tenant_id               = data.azurerm_key_vault.this["selected"].tenant_id
  object_id               = each.value.principal
  certificate_permissions = each.key == "routing" ? ["Get"] : []
  secret_permissions      = ["Get"]
}
