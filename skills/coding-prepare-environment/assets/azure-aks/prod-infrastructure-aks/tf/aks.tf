resource "azurerm_kubernetes_cluster" "this" {
  name                    = lower(local.prefix)
  location                = azurerm_resource_group.this.location
  resource_group_name     = azurerm_resource_group.this.name
  dns_prefix              = local.prefix
  local_account_disabled  = true
  private_cluster_enabled = false

  api_server_access_profile {
    authorized_ip_ranges = [var.operator_cidr]
  }
  default_node_pool {
    name                        = "system"
    vm_size                     = "Standard_D4s_v5"
    temporary_name_for_rotation = "temppool"
    vnet_subnet_id              = azurerm_subnet.aks.id
    node_count                  = 2
  }
  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"
    pod_cidr            = "10.244.0.0/16"
  }
  identity {
    type = "SystemAssigned"
  }
  azure_active_directory_role_based_access_control {
    admin_group_object_ids = [local.admin_group_object_id]
    azure_rbac_enabled     = true
  }
  dynamic "web_app_routing" {
    for_each = local.enable_legacy_web_app_routing ? [1] : []
    content {
      dns_zone_ids = [for zone in data.azurerm_dns_zone.these : zone.id]
    }
  }
  dynamic "key_vault_secrets_provider" {
    for_each = local.key_vault[*]
    content {
      secret_rotation_enabled = true
    }
  }
  tags = local.custom_tags
}
