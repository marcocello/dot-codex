# For new projects only. Import an existing project and reconcile its plan before changes.
variable "project" {
  type = object({ name = string, group_id = number, pipeline = string })
}
resource "gitlab_project" "app" {
  name             = var.project.name
  namespace_id     = var.project.group_id
  visibility_level = "private"
  ci_config_path   = var.project.pipeline
  lifecycle {
    prevent_destroy = true
  }
}
