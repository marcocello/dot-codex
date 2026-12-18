data "azuread_client_config" "this" {
  count = var.admin_group_object_id == null ? 1 : 0
}
resource "azuread_group" "cluster_admins" {
  count            = var.admin_group_object_id == null ? 1 : 0
  display_name     = upper("${local.prefix}-aksclusteradmin")
  owners           = [data.azuread_client_config.this[0].object_id]
  members          = local.admin_group_member_object_ids
  security_enabled = true
  lifecycle {
    precondition {
      condition     = length(local.admin_group_member_object_ids) > 0
      error_message = "Supply an existing group or explicit operator members."
    }
  }
}
locals {
  admin_group_object_id = var.admin_group_object_id == null ? azuread_group.cluster_admins[0].object_id : var.admin_group_object_id
}
resource "azurerm_role_assignment" "cluster_admins" {
  scope                = azurerm_kubernetes_cluster.this.id
  role_definition_name = "Azure Kubernetes Service RBAC Cluster Admin"
  principal_id         = local.admin_group_object_id
}
resource "azurerm_role_assignment" "cluster_users" {
  scope                = azurerm_kubernetes_cluster.this.id
  role_definition_name = "Azure Kubernetes Service Cluster User Role"
  principal_id         = local.admin_group_object_id
}
data "azurerm_container_registry" "this" {
  for_each            = local.containerregistry == null ? {} : { selected = local.containerregistry }
  name                = each.value.name
  resource_group_name = each.value.resource_group_name
}
resource "azurerm_role_assignment" "acrpull_role" {
  count                            = local.containerregistry == null ? 0 : 1
  scope                            = data.azurerm_container_registry.this["selected"].id
  role_definition_name             = "AcrPull"
  principal_id                     = azurerm_kubernetes_cluster.this.kubelet_identity[0].object_id
  skip_service_principal_aad_check = true
}
resource "azurerm_role_assignment" "k8s_sp_cluster_admin" {
  count                = local.grant_control_plane_cluster_admin ? 1 : 0
  scope                = azurerm_kubernetes_cluster.this.id
  role_definition_name = "Azure Kubernetes Service RBAC Cluster Admin"
  principal_id         = azurerm_kubernetes_cluster.this.identity[0].principal_id
}
resource "azurerm_role_assignment" "k8s_sp_contributor" {
  count                = local.grant_control_plane_contributor ? 1 : 0
  scope                = azurerm_resource_group.this.id
  role_definition_name = "Contributor"
  principal_id         = azurerm_kubernetes_cluster.this.identity[0].principal_id
}
resource "azurerm_role_assignment" "dns" {
  for_each             = data.azurerm_dns_zone.these
  scope                = each.value.id
  role_definition_name = "DNS Zone Contributor"
  principal_id         = azurerm_kubernetes_cluster.this.web_app_routing[0].web_app_routing_identity[0].object_id
}
