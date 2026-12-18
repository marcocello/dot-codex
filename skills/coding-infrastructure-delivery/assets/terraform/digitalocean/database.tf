variable "postgres" {
  type = object({ size = string, version = string, nodes = number, vpc_id = string, cluster_id = string })
}
resource "digitalocean_database_cluster" "app" {
  name                 = "${local.prefix}-db"
  engine               = "pg"
  version              = var.postgres.version
  size                 = var.postgres.size
  region               = local.input.location
  node_count           = var.postgres.nodes
  private_network_uuid = var.postgres.vpc_id
  lifecycle {
    prevent_destroy = true
  }
}
resource "digitalocean_database_firewall" "app" {
  cluster_id = digitalocean_database_cluster.app.id
  rule {
    type  = "k8s"
    value = var.postgres.cluster_id
  }
}
output "private_database_host" {
  value = digitalocean_database_cluster.app.private_host
}
