# Optional private VM. The selected subnet supplies controlled egress and management access.
variable "vm" {
  type = object({ size = string, subnet_id = string, ssh_key = string, image_id = string })
}
resource "azurerm_network_interface" "vm" {
  name                = "${local.prefix}-nic"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.custom_tags
  ip_configuration {
    name                          = "private"
    subnet_id                     = var.vm.subnet_id
    private_ip_address_allocation = "Dynamic"
  }
}
resource "azurerm_linux_virtual_machine" "vm" {
  name                            = local.prefix
  location                        = azurerm_resource_group.this.location
  resource_group_name             = azurerm_resource_group.this.name
  network_interface_ids           = [azurerm_network_interface.vm.id]
  size                            = var.vm.size
  admin_username                  = "operator"
  disable_password_authentication = true
  source_image_id                 = var.vm.image_id
  admin_ssh_key {
    username   = "operator"
    public_key = var.vm.ssh_key
  }
  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "StandardSSD_LRS"
  }
  tags = local.custom_tags
}
