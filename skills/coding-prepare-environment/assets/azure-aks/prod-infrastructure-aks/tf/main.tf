data "azurerm_subscription" "this" {
}

data "azurerm_client_config" "this" {
}

data "azuread_client_config" "this" {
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
  prefix_cut       = join("", compact([substr(local.input.stage, 0, 3), substr(local.input.project, 0, 3), substr(local.input.component, 0, 3)]))
  custom_tags = local.input
}

locals {
  containerregistry = {
    name = # add registry name
    rg   = "prod-infrastructure-containerregistry-rg"
  }
}

locals {
  dns_zones = tomap({
    # add dns zones
  })
}
