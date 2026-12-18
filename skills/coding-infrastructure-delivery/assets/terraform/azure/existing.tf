# Use in an application root. The platform retains the cluster and registry.
variable "platform" {
  type = object({
    cluster        = string
    cluster_group  = string
    registry       = string
    registry_group = string
  })
}
data "azurerm_kubernetes_cluster" "platform" {
  name                = var.platform.cluster
  resource_group_name = var.platform.cluster_group
}
data "azurerm_container_registry" "platform" {
  name                = var.platform.registry
  resource_group_name = var.platform.registry_group
}
output "platform" {
  value = {
    cluster_id = data.azurerm_kubernetes_cluster.platform.id
    context    = data.azurerm_kubernetes_cluster.platform.name
    registry   = data.azurerm_container_registry.platform.login_server
  }
}
