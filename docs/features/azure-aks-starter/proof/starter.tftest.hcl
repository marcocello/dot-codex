mock_provider "azurerm" {}
mock_provider "azuread" {}

variables {
  admin_group_object_id = "00000000-0000-4000-8000-000000000001"
  operator_cidr         = "198.51.100.10/32"
}

run "prod_cluster" {
  command = plan

  assert {
    condition     = output.resource_group_name == "prod-infrastructure-aks-rg" && output.cluster_name == "prod-infrastructure-aks"
    error_message = "The generated root must expose the resource group and cluster names for the Azure CLI."
  }

  assert {
    condition     = azurerm_resource_group.this.tags["stage"] == "prod" && azurerm_kubernetes_cluster.this.tags["stage"] == "prod"
    error_message = "The generated resource group and cluster must carry the prod stage tag."
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.resource_group_name == azurerm_resource_group.this.name && azurerm_kubernetes_cluster.this.identity[0].type == "SystemAssigned"
    error_message = "The cluster must use the generated resource group and a system-assigned managed identity."
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.default_node_pool[0].node_count == 2 && azurerm_kubernetes_cluster.this.default_node_pool[0].vm_size == "Standard_D4s_v5"
    error_message = "The starter must plan two D-series system nodes."
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.local_account_disabled && contains(azurerm_kubernetes_cluster.this.azure_active_directory_role_based_access_control[0].admin_group_object_ids, var.admin_group_object_id)
    error_message = "The supplied Entra group must administer the cluster, with local accounts disabled."
  }

  assert {
    condition = (
      azurerm_kubernetes_cluster.this.azure_active_directory_role_based_access_control[0].azure_rbac_enabled &&
      length(azuread_group.cluster_admins) == 0 &&
      azurerm_role_assignment.cluster_admins.principal_id == var.admin_group_object_id &&
      azurerm_role_assignment.cluster_admins.role_definition_name == "Azure Kubernetes Service RBAC Cluster Admin" &&
      azurerm_role_assignment.cluster_users.role_definition_name == "Azure Kubernetes Service Cluster User Role"
    )
    error_message = "The selected Entra group must have Azure RBAC administrator and user credential access."
  }

  assert {
    condition = (
      length(azurerm_role_assignment.acrpull_role) == 0 &&
      length(azurerm_role_assignment.k8s_sp_cluster_admin) == 0 &&
      length(azurerm_role_assignment.k8s_sp_contributor) == 0 &&
      length(azurerm_role_assignment.dns) == 0 &&
      length(azurerm_kubernetes_cluster.this.web_app_routing) == 0 &&
      length(azurerm_role_assignment.keyvault) == 0 &&
      length(azurerm_key_vault_access_policy.keyvault) == 0
    )
    error_message = "Optional integrations and control-plane role grants must be disabled until configured."
  }

  assert {
    condition     = !azurerm_kubernetes_cluster.this.private_cluster_enabled && azurerm_kubernetes_cluster.this.api_server_access_profile[0].authorized_ip_ranges == toset([var.operator_cidr])
    error_message = "The public API must be restricted to the supplied operator CIDR."
  }
}

run "reject_empty_admin_group" {
  command = plan

  variables {
    admin_group_object_id = null
  }

  expect_failures = [azuread_group.cluster_admins]
}

run "reject_unrestricted_access" {
  command = plan

  variables {
    operator_cidr = "0.0.0.0/0"
  }

  expect_failures = [var.operator_cidr]
}
