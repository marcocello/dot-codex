# Existing zone, vault and certificate metadata. Keep issuance and DNS writers separate.
variable "route" {
  type = object({ zone = string, zone_group = string, vault = string, vault_group = string, certificate = string })
}
data "azurerm_dns_zone" "app" {
  name                = var.route.zone
  resource_group_name = var.route.zone_group
}
data "azurerm_key_vault" "app" {
  name                = var.route.vault
  resource_group_name = var.route.vault_group
}
output "route" {
  value = {
    host            = "${local.prefix_dns}.${data.azurerm_dns_zone.app.name}"
    certificate_uri = "${data.azurerm_key_vault.app.vault_uri}certificates/${var.route.certificate}"
  }
}
