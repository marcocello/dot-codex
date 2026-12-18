resource "azurerm_virtual_network" "this" {
  name                = lower(join("-", [local.prefix, "vnet"]))
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  address_space       = ["10.60.0.0/16"]
  tags                = local.custom_tags
}

resource "azurerm_subnet" "aks" {
  name                 = lower(join("-", [local.prefix, "subnet"]))
  resource_group_name  = azurerm_resource_group.this.name
  address_prefixes     = ["10.60.0.0/24"]
  virtual_network_name = azurerm_virtual_network.this.name
}

data "azurerm_dns_zone" "these" {
  for_each            = local.enable_legacy_web_app_routing ? local.dns_zones : {}
  name                = each.value.name
  resource_group_name = each.value.resource_group_name
}
