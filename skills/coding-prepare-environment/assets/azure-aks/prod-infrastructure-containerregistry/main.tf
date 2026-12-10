locals {
  input = {
    stage     = "prod"
    project   = "infrastructure"
    component = "containerregistry"
    cloud     = "azure"
    location  = "italynorth"
    managedBy = "terraform"
  }

  prefix      = join("-", [local.input.stage, local.input.project, local.input.component])
  custom_tags = local.input
}
