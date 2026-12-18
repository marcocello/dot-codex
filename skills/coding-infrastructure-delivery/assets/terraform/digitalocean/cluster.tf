variable "pool" {
  type = object({ version = string, size = string, nodes = number })
}
resource "digitalocean_kubernetes_cluster" "platform" {
  name    = local.prefix
  region  = local.input.location
  version = var.pool.version
  node_pool {
    name       = "${local.prefix}-nodes"
    size       = var.pool.size
    node_count = var.pool.nodes
  }
}
output "cluster_id" {
  value = digitalocean_kubernetes_cluster.platform.id
}
