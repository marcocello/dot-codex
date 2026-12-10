output "resource_group_name" {
  description = "Azure resource group that contains the AKS cluster."
  value       = azurerm_resource_group.this.name
}

output "cluster_name" {
  description = "AKS cluster name for Azure CLI operations."
  value       = azurerm_kubernetes_cluster.this.name
}

output "cluster_admin_group_object_id" {
  description = "Microsoft Entra security group with cluster administrator access."
  value       = local.admin_group_object_id
}
