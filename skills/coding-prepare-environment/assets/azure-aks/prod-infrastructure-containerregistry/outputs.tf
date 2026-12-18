output "registry_name" {
  value = azurerm_container_registry.this.name
}
output "resource_group_name" {
  value = azurerm_resource_group.this.name
}
output "login_server" {
  value = azurerm_container_registry.this.login_server
}
