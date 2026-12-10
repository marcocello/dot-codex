resource "azurerm_container_registry" "this" {
  name                = # add_registry_name
  resource_group_name = azurerm_resource_group.this.name
  location            = azurerm_resource_group.this.location
  sku                 = "Standard"
  admin_enabled       = true
  tags                = local.custom_tags
}