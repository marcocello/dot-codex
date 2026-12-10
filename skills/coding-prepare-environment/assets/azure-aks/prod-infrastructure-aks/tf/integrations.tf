locals {
  # Required when Terraform creates the Entra admin group.
  admin_group_member_object_ids = []

  # Use registry_name and resource_group_name from the registry root.
  containerregistry = null

  # Legacy NGINX routing is for existing installations.
  enable_legacy_web_app_routing = false
  dns_zones                     = {}

  # Existing vault settings use name, resource_group_name, and rbac_enabled.
  key_vault = null

  # Enable only the control-plane grants required by the deployment.
  grant_control_plane_cluster_admin = false
  grant_control_plane_contributor   = false
}
