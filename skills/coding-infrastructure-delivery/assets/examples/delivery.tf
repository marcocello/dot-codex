# Combine with azure/existing.tf or supply the equivalent from the owning platform.
variable "release" {
  type = object({ branch = string, namespace = string, repository = string })
}
output "delivery" {
  value = merge(var.release, {
    server   = "https://${data.azurerm_kubernetes_cluster.platform.fqdn}:443"
    context  = data.azurerm_kubernetes_cluster.platform.name
    registry = data.azurerm_container_registry.platform.login_server
  })
}
