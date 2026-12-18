variable "registry" {
  type = object({ name = string, tier = string })
}
resource "digitalocean_container_registry" "platform" {
  name                   = var.registry.name
  subscription_tier_slug = var.registry.tier
  region                 = local.input.location
}
output "registry_endpoint" {
  value = digitalocean_container_registry.platform.endpoint
}
