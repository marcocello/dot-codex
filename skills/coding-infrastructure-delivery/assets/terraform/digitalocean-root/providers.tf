terraform {
  required_providers {
    digitalocean = {
      source  = "digitalocean/digitalocean"
      version = "~> 2.104"
    }
  }
}

provider "digitalocean" {
  # Supply DIGITALOCEAN_TOKEN through the operator environment.
}
