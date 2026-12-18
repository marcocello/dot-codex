# Use a selected existing storage account. Preserve account access restrictions.
variable "blob_account_id" {
  type = string
}
resource "azurerm_storage_container" "uploads" {
  name                  = "${local.prefix}-uploads"
  storage_account_id    = var.blob_account_id
  container_access_type = "private"
  lifecycle {
    prevent_destroy = true
  }
}
