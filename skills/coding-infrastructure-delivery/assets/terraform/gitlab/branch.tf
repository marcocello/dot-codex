variable "release_branch" {
  type = string
}
resource "gitlab_branch_protection" "release" {
  project            = gitlab_project.app.id
  branch             = var.release_branch
  push_access_level  = "no one"
  merge_access_level = "maintainer"
  allow_force_push   = false
}
