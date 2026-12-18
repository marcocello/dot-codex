variable "volume_gib" {
  type = number
}
resource "digitalocean_volume" "data" {
  name   = "${local.prefix}-data"
  region = local.input.location
  size   = var.volume_gib
  lifecycle {
    prevent_destroy = true
  }
}
output "volume_id" {
  value = digitalocean_volume.data.id
}
