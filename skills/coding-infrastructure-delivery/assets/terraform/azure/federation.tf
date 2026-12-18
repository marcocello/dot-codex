# Use with identity.tf and an OIDC-enabled cluster. Select one service account.
variable "workload" {
  type = object({ issuer = string, namespace = string, service_account = string })
}
resource "azurerm_federated_identity_credential" "workload" {
  name                = local.prefix
  parent_id           = azurerm_user_assigned_identity.workload.id
  resource_group_name = azurerm_resource_group.this.name
  issuer              = var.workload.issuer
  audience            = ["api://AzureADTokenExchange"]
  subject             = "system:serviceaccount:${var.workload.namespace}:${var.workload.service_account}"
}
