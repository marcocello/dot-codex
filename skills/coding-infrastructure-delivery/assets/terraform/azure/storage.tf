# Optional single-workload disk. Bind it through an approved CSI volume.
variable "disk_gib" {
  type = number
}
resource "azurerm_managed_disk" "data" {
  name                 = "${local.prefix}-data"
  location             = azurerm_resource_group.this.location
  resource_group_name  = azurerm_resource_group.this.name
  storage_account_type = "StandardSSD_LRS"
  create_option        = "Empty"
  disk_size_gb         = var.disk_gib
  tags                 = local.custom_tags
  lifecycle {
    prevent_destroy = true
  }
}
output "disk_id" {
  value = azurerm_managed_disk.data.id
}
