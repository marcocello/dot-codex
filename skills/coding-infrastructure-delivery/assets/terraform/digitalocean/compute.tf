# Use a firewall tag with reviewed rules in place before provisioning.
variable "vm" {
  type = object({ size = string, image = string, ssh_key = string, vpc_id = string, firewall_tag = string })
}
resource "digitalocean_droplet" "vm" {
  name       = local.prefix
  region     = local.input.location
  size       = var.vm.size
  image      = var.vm.image
  ssh_keys   = [var.vm.ssh_key]
  vpc_uuid   = var.vm.vpc_id
  tags       = [var.vm.firewall_tag]
  monitoring = true
}
