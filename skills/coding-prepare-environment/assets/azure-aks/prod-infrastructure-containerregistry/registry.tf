resource "random_id" "suffix" {
  byte_length = 5
}
resource "azurerm_container_registry" "this" {
  name                 = "prodinfraacr${random_id.suffix.hex}"
  resource_group_name  = azurerm_resource_group.this.name
  location             = azurerm_resource_group.this.location
  sku                  = "Basic"
  role_assignment_mode = "LegacyRegistryPermissions"
  admin_enabled        = false
  tags                 = local.custom_tags
}
