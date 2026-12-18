variable "bucket" {
  type = string
}
resource "digitalocean_spaces_bucket" "uploads" {
  name   = var.bucket
  region = local.input.location
  acl    = "private"
  versioning {
    enabled = true
  }
  lifecycle {
    prevent_destroy = true
  }
}
