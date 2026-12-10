# Terraform patterns

Use the bundled [Azure](../assets/terraform/azure-root) or [DigitalOcean](../assets/terraform/digitalocean-root) starter for a new environment root. For an existing root, adapt only the needed parts and preserve state and resource addresses. Explicit user instructions and established project conventions take precedence.

For an AKS infrastructure project, follow the [standalone AKS guide](../../coding-prepare-environment/references/terraform.md#standalone-azure-aks-repository). The starter provides separate cluster and container registry roots with distinct backend keys, cluster RBAC, optional integrations, and the standalone `prod-terraformstate/` bootstrap.

The starters use shared naming locals, fixed configuration in `local.input`, a primary resource named `this`, and separate provider, backend and organizational files. Derive resource names from locals and add capability files only as needed. Keep credentials in the operator environment, not in locals or source files. Select supported Terraform and provider versions for the target and replace all `REPLACE_*` markers. These roots are starting points, not complete application deployments.

Azure uses a resource group; DigitalOcean uses a Project and tags. A DigitalOcean Project does not provide Azure resource-group containment or inherited tags. Associate resource URNs with the selected Project through one owner, and verify tags against provider constraints. Existing state backends take precedence over starter defaults. For the DigitalOcean Spaces backend, backend and provider credentials are separate; verify private access and lock contention on the actual backend before concurrent use.

Check which root already owns each resource, certificate and DNS zone. Resolve state location, locking and provider credentials separately. Add the capabilities the selected architecture needs, preserving existing addresses and state. Inspect both creates and unexpected destroys in an authorized plan. A mocked provider or `validate` does not prove access, state locking, certificate issuance or resource readiness.
