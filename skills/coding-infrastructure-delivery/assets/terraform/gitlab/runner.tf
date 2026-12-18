# Registration only. Protect Terraform state as a credential store.
variable "runner" {
  type = object({ group_id = number, tag = string })
}
resource "gitlab_user_runner" "group" {
  runner_type  = "group_type"
  group_id     = var.runner.group_id
  description  = "Protected release runner"
  access_level = "ref_protected"
  tag_list     = [var.runner.tag]
  untagged     = false
  paused       = true
}
