terraform {
  required_version = ">= 1.5.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
  backend "azurerm" {}
}

provider "azurerm" {
  features {}
}

# Replace these values before planning. Each environment owns separate resources.
locals {
  input = {
    stage         = "prod"
    project       = "replace-project"
    location      = "REPLACE_LOCATION"
    registry_name = "REPLACEprodregistry"
    node_vm_size  = "Standard_D2s_v5"
    node_count    = 1
  }
  prefix = "${local.input.project}-${local.input.stage}"
  tags   = { environment = local.input.stage, managed_by = "terraform" }
}

resource "azurerm_resource_group" "app" {
  name     = "${local.prefix}-rg"
  location = local.input.location
  tags     = local.tags
}

resource "azurerm_container_registry" "app" {
  name                = local.input.registry_name
  resource_group_name = azurerm_resource_group.app.name
  location            = azurerm_resource_group.app.location
  sku                 = "Standard"
  admin_enabled       = false
  tags                = local.tags
}

resource "azurerm_kubernetes_cluster" "app" {
  name                = "${local.prefix}-aks"
  location            = azurerm_resource_group.app.location
  resource_group_name = azurerm_resource_group.app.name
  dns_prefix          = "${local.prefix}-aks"

  default_node_pool {
    name       = "system"
    node_count = local.input.node_count
    vm_size    = local.input.node_vm_size
  }

  identity {
    type = "SystemAssigned"
  }

  tags = local.tags
}

# This uses the registry's RBAC permission mode, not ABAC repository permissions.
resource "azurerm_role_assignment" "aks_pull" {
  scope                = azurerm_container_registry.app.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_kubernetes_cluster.app.kubelet_identity[0].object_id
}

output "resource_group_name" { value = azurerm_resource_group.app.name }
output "cluster_name" { value = azurerm_kubernetes_cluster.app.name }
output "registry_name" { value = azurerm_container_registry.app.name }
output "registry_login_server" { value = azurerm_container_registry.app.login_server }
