terraform {
  required_providers {
    gitlab = {
      source  = "gitlabhq/gitlab"
      version = "~> 19.6"
    }
  }
}
provider "gitlab" {
  # Operator or CI supplies GITLAB_BASE_URL and GITLAB_TOKEN.
}
