# Private PostgreSQL with an existing Entra administrator group.
variable "postgres" {
  type = object({
    name                = string, version = string, sku = string, subnet_id = string,
    private_dns_zone_id = string, group_id = string, group_name = string
  })
}
resource "azurerm_postgresql_flexible_server" "app" {
  name                          = var.postgres.name
  resource_group_name           = azurerm_resource_group.this.name
  location                      = azurerm_resource_group.this.location
  version                       = var.postgres.version
  sku_name                      = var.postgres.sku
  delegated_subnet_id           = var.postgres.subnet_id
  private_dns_zone_id           = var.postgres.private_dns_zone_id
  public_network_access_enabled = false
  authentication {
    active_directory_auth_enabled = true
    password_auth_enabled         = false
    tenant_id                     = data.azurerm_client_config.this.tenant_id
  }
  tags = local.custom_tags
  lifecycle {
    prevent_destroy = true
  }
}
resource "azurerm_postgresql_flexible_server_active_directory_administrator" "operators" {
  server_name         = azurerm_postgresql_flexible_server.app.name
  resource_group_name = azurerm_resource_group.this.name
  tenant_id           = data.azurerm_client_config.this.tenant_id
  object_id           = var.postgres.group_id
  principal_name      = var.postgres.group_name
  principal_type      = "Group"
}
