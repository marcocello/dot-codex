mock_provider "azurerm" {
  mock_data "azurerm_kubernetes_cluster" {
    defaults = {
      fqdn = "cluster.example.invalid"
    }
  }
  mock_data "azurerm_container_registry" {
    defaults = {
      login_server = "registry.example.invalid"
    }
  }
}
variables {
  platform = {
    cluster        = "example-cluster"
    cluster_group  = "platform"
    registry       = "exampleimages"
    registry_group = "images"
  }
  release = {
    branch     = "integration"
    namespace  = "dev-orders"
    repository = "orders/api"
  }
}
run "shared_target" {
  command = apply
  assert {
    condition     = output.delivery == jsondecode(file("expected.json"))
    error_message = "The exported destination must match the application consumer's target."
  }
}
