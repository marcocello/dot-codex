resource "azurerm_kubernetes_cluster" "this" {
  name                = lower(join("-", [local.prefix, "aks"]))
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  dns_prefix          = "aks"

  default_node_pool {
    name                        = lower(join("", [local.prefix_cut, "aks"]))
    vm_size                     = "Standard_D4s_v5"
    temporary_name_for_rotation = "temppool"
    vnet_subnet_id              = azurerm_subnet.aks.id
    auto_scaling_enabled        = "false"
    node_count                  = "1"
    os_disk_size_gb             = 100
    max_pods                    = 50
  }

  web_app_routing {
    dns_zone_ids = [for zone in values(data.azurerm_dns_zone.these) : zone.id]
  }
  node_resource_group = lower(join("_", [local.prefix,"mc-rg"]))
  
  azure_policy_enabled = true

  # oms_agent {
  #   log_analytics_workspace_id = azurerm_log_analytics_workspace.this.id
  # }

  identity {
    type = "SystemAssigned"
  }

  key_vault_secrets_provider {
    secret_rotation_enabled = true
  }

  azure_active_directory_role_based_access_control {
    tenant_id               = data.azurerm_client_config.this.tenant_id
    admin_group_object_ids  = [azuread_group.cluster_admins.object_id]
    azure_rbac_enabled      = true
  }

  tags              = local.custom_tags
}