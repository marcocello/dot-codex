variable "operator_cidr" {
  type = string
  validation {
    condition     = can(cidrnetmask(var.operator_cidr)) && !endswith(var.operator_cidr, "/0")
    error_message = "Use an approved, restricted IPv4 network."
  }
}
variable "admin_group_object_id" {
  type    = string
  default = null
}
locals {
  input = {
    stage     = "prod"
    project   = "infrastructure"
    component = "aks"
    cloud     = "azure"
    location  = "italynorth"
    managedBy = "terraform"
  }
  prefix      = join("-", [local.input.stage, local.input.project, local.input.component])
  custom_tags = local.input
}
