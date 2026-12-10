mock_provider "azurerm" {
  mock_resource "azurerm_container_registry" {
    defaults = {
      login_server = "prodinfraacr0123456789.azurecr.io"
    }
  }
}

mock_provider "random" {
  mock_resource "random_id" {
    defaults = {
      hex = "0123456789"
    }
  }
}

run "independent_registry" {
  command = apply

  assert {
    condition = (
      output.registry_name == "prodinfraacr0123456789" &&
      output.resource_group_name == "prod-infrastructure-containerregistry-rg" &&
      output.login_server == "prodinfraacr0123456789.azurecr.io" &&
      azurerm_container_registry.this.resource_group_name == azurerm_resource_group.this.name &&
      azurerm_container_registry.this.sku == "Basic" &&
      !azurerm_container_registry.this.admin_enabled &&
      azurerm_container_registry.this.role_assignment_mode == "LegacyRegistryPermissions" &&
      azurerm_container_registry.this.tags["stage"] == "prod"
    )
    error_message = "The registry root must produce the registry connection details with Basic SKU and AcrPull-compatible authorization."
  }
}
