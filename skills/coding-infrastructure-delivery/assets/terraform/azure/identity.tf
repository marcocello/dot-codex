# Optional workload identity. A grant and federation are separate decisions.
resource "azurerm_user_assigned_identity" "workload" {
  name                = "${local.prefix}-workload"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.custom_tags
}
output "workload_client_id" {
  value = azurerm_user_assigned_identity.workload.client_id
}
