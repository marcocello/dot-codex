variable "file_account" {
  type = object({ name = string, quota_gib = number })
}
resource "azurerm_storage_account" "files" {
  name                            = var.file_account.name
  resource_group_name             = azurerm_resource_group.this.name
  location                        = azurerm_resource_group.this.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  allow_nested_items_to_be_public = false
  tags                            = local.custom_tags
  lifecycle {
    prevent_destroy = true
  }
}
resource "azurerm_storage_share" "data" {
  name               = "${local.prefix}-data"
  storage_account_id = azurerm_storage_account.files.id
  quota              = var.file_account.quota_gib
  lifecycle {
    prevent_destroy = true
  }
}
