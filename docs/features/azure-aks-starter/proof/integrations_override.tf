locals {
  admin_group_member_object_ids = ["00000000-0000-4000-8000-000000000001"]
  containerregistry = {
    name                = "prodinfraacr0123456789"
    resource_group_name = "prod-infrastructure-containerregistry-rg"
  }
  enable_legacy_web_app_routing = true
  dns_zones = {
    public = {
      name                = "example.com"
      resource_group_name = "test-dns-rg"
    }
  }
  key_vault = {
    name                = "test-kv"
    resource_group_name = "test-vault-rg"
    rbac_enabled        = true
  }
  grant_control_plane_cluster_admin = true
  grant_control_plane_contributor   = true
}

# The mock provider cannot synthesize an omitted kubelet_identity block.
resource "azurerm_kubernetes_cluster" "this" {
  identity {
    type         = "UserAssigned"
    identity_ids = ["/subscriptions/00000000-0000-4000-8000-000000000000/resourceGroups/prod-infrastructure-aks-rg/providers/Microsoft.ManagedIdentity/userAssignedIdentities/test-control-plane"]
  }

  kubelet_identity {
    client_id                 = "00000000-0000-4000-8000-000000000009"
    object_id                 = "00000000-0000-4000-8000-000000000006"
    user_assigned_identity_id = "/subscriptions/00000000-0000-4000-8000-000000000000/resourceGroups/prod-infrastructure-aks-rg/providers/Microsoft.ManagedIdentity/userAssignedIdentities/test-kubelet"
  }
}
