mock_provider "azuread" {
  mock_data "azuread_client_config" {
    defaults = {
      object_id = "00000000-0000-4000-8000-000000000002"
    }
  }

  mock_resource "azuread_group" {
    defaults = {
      object_id = "00000000-0000-4000-8000-000000000003"
    }
  }
}

mock_provider "azurerm" {
  mock_resource "azurerm_subnet" {
    defaults = {
      id = "/subscriptions/00000000-0000-4000-8000-000000000000/resourceGroups/prod-infrastructure-aks-rg/providers/Microsoft.Network/virtualNetworks/test/subnets/system"
    }
  }

  mock_resource "azurerm_resource_group" {
    defaults = {
      id = "/subscriptions/00000000-0000-4000-8000-000000000000/resourceGroups/prod-infrastructure-aks-rg"
    }
  }

  mock_resource "azurerm_kubernetes_cluster" {
    defaults = {
      id = "/subscriptions/00000000-0000-4000-8000-000000000000/resourceGroups/prod-infrastructure-aks-rg/providers/Microsoft.ContainerService/managedClusters/prod-infrastructure-aks"
      identity = {
        principal_id = "00000000-0000-4000-8000-000000000005"
      }
      kubelet_identity = {
        object_id = "00000000-0000-4000-8000-000000000006"
      }
      web_app_routing = {
        web_app_routing_identity = [{
          object_id = "00000000-0000-4000-8000-000000000007"
        }]
      }
      key_vault_secrets_provider = {
        secret_identity = [{
          object_id = "00000000-0000-4000-8000-000000000008"
        }]
      }
    }
  }

  mock_data "azurerm_container_registry" {
    defaults = {
      id = "/subscriptions/00000000-0000-4000-8000-000000000000/resourceGroups/prod-infrastructure-containerregistry-rg/providers/Microsoft.ContainerRegistry/registries/prodinfraacr0123456789"
    }
  }

  mock_data "azurerm_dns_zone" {
    defaults = {
      id = "/subscriptions/00000000-0000-4000-8000-000000000000/resourceGroups/test-dns-rg/providers/Microsoft.Network/dnsZones/example.com"
    }
  }

  mock_data "azurerm_key_vault" {
    defaults = {
      id                         = "/subscriptions/00000000-0000-4000-8000-000000000000/resourceGroups/test-vault-rg/providers/Microsoft.KeyVault/vaults/test-kv"
      tenant_id                  = "00000000-0000-4000-8000-000000000004"
      rbac_authorization_enabled = true
    }
  }
}

variables {
  operator_cidr = "198.51.100.10/32"
}

run "integrated_roles" {
  command = apply

  assert {
    condition = (
      azuread_group.cluster_admins[0].display_name == "PROD-INFRASTRUCTURE-AKS-AKSCLUSTERADMIN" &&
      azuread_group.cluster_admins[0].security_enabled &&
      one(azuread_group.cluster_admins[0].owners) == data.azuread_client_config.this[0].object_id &&
      azuread_group.cluster_admins[0].members == toset(local.admin_group_member_object_ids) &&
      azurerm_role_assignment.cluster_admins.principal_id == azuread_group.cluster_admins[0].object_id &&
      azurerm_role_assignment.cluster_admins.scope == azurerm_kubernetes_cluster.this.id &&
      azurerm_role_assignment.cluster_users.scope == azurerm_kubernetes_cluster.this.id
    )
    error_message = "The generated Entra group must have explicit owners and members and receive cluster-scoped access."
  }

  assert {
    condition = (
      azurerm_role_assignment.acrpull_role[0].role_definition_name == "AcrPull" &&
      azurerm_role_assignment.acrpull_role[0].scope == data.azurerm_container_registry.this["selected"].id &&
      azurerm_role_assignment.acrpull_role[0].principal_id == azurerm_kubernetes_cluster.this.kubelet_identity[0].object_id
    )
    error_message = "The kubelet must receive image pull access on the selected registry."
  }

  assert {
    condition = (
      azurerm_role_assignment.k8s_sp_cluster_admin[0].scope == azurerm_kubernetes_cluster.this.id &&
      azurerm_role_assignment.k8s_sp_cluster_admin[0].role_definition_name == "Azure Kubernetes Service RBAC Cluster Admin" &&
      azurerm_role_assignment.k8s_sp_cluster_admin[0].principal_id == azurerm_kubernetes_cluster.this.identity[0].principal_id &&
      azurerm_role_assignment.k8s_sp_contributor[0].scope == azurerm_resource_group.this.id &&
      azurerm_role_assignment.k8s_sp_contributor[0].role_definition_name == "Contributor" &&
      azurerm_role_assignment.k8s_sp_contributor[0].principal_id == azurerm_kubernetes_cluster.this.identity[0].principal_id
    )
    error_message = "The requested control-plane grants must use the control-plane identity and the correct scopes."
  }

  assert {
    condition = (
      toset(azurerm_kubernetes_cluster.this.web_app_routing[0].dns_zone_ids) == toset([data.azurerm_dns_zone.these["public"].id]) &&
      azurerm_role_assignment.dns["public"].scope == data.azurerm_dns_zone.these["public"].id &&
      azurerm_role_assignment.dns["public"].role_definition_name == "DNS Zone Contributor" &&
      azurerm_role_assignment.dns["public"].principal_id == azurerm_kubernetes_cluster.this.web_app_routing[0].web_app_routing_identity[0].object_id
    )
    error_message = "Application routing must use the selected DNS zone and its identity must have zone-scoped access."
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.key_vault_secrets_provider[0].secret_rotation_enabled
    error_message = "The configured Key Vault CSI integration must enable secret rotation."
  }

  assert {
    condition = local.key_vault.rbac_enabled ? (
      length(azurerm_key_vault_access_policy.keyvault) == 0 &&
      azurerm_role_assignment.keyvault["csi"].scope == data.azurerm_key_vault.this["selected"].id &&
      azurerm_role_assignment.keyvault["csi"].role_definition_name == "Key Vault Secrets User" &&
      azurerm_role_assignment.keyvault["csi"].principal_id == azurerm_kubernetes_cluster.this.key_vault_secrets_provider[0].secret_identity[0].object_id &&
      azurerm_role_assignment.keyvault["routing"].scope == data.azurerm_key_vault.this["selected"].id &&
      azurerm_role_assignment.keyvault["routing"].role_definition_name == "Key Vault Certificate User" &&
      azurerm_role_assignment.keyvault["routing"].principal_id == azurerm_kubernetes_cluster.this.web_app_routing[0].web_app_routing_identity[0].object_id
      ) : (
      length(azurerm_role_assignment.keyvault) == 0 &&
      azurerm_key_vault_access_policy.keyvault["csi"].key_vault_id == data.azurerm_key_vault.this["selected"].id &&
      azurerm_key_vault_access_policy.keyvault["csi"].object_id == azurerm_kubernetes_cluster.this.key_vault_secrets_provider[0].secret_identity[0].object_id &&
      toset(azurerm_key_vault_access_policy.keyvault["csi"].secret_permissions) == toset(["Get"]) &&
      azurerm_key_vault_access_policy.keyvault["csi"].key_permissions == null &&
      length(azurerm_key_vault_access_policy.keyvault["csi"].certificate_permissions) == 0 &&
      azurerm_key_vault_access_policy.keyvault["routing"].key_vault_id == data.azurerm_key_vault.this["selected"].id &&
      azurerm_key_vault_access_policy.keyvault["routing"].object_id == azurerm_kubernetes_cluster.this.web_app_routing[0].web_app_routing_identity[0].object_id &&
      toset(azurerm_key_vault_access_policy.keyvault["routing"].certificate_permissions) == toset(["Get"]) &&
      toset(azurerm_key_vault_access_policy.keyvault["routing"].secret_permissions) == toset(["Get"]) &&
      azurerm_key_vault_access_policy.keyvault["routing"].key_permissions == null
    )
    error_message = "Only the matching Key Vault access model must grant each identity read access."
  }
}
