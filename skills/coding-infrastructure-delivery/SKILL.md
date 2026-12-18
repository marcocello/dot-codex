---
name: coding-infrastructure-delivery
description: Design, prepare or review infrastructure and release paths across repositories. Compose Terraform, Kubernetes and CI/CD assets for new or existing platforms, including Azure, DigitalOcean, GitLab, Azure Pipelines and GitHub Actions. Route running incidents to runtime operations.
---

# Infrastructure delivery

Start from what the operator or developer should be able to do. For a new integration or a material design change, use [architecture selection](references/architecture-selection.md) with [Product Partner](../coding-product-partner/SKILL.md). Investigate before asking. Resolve consequential choices before building their dependent parts. For a settled change, go directly to the affected pattern.

Trace source → build → published artifact → runtime → consumer across the actual repositories. Use the existing configuration and accepted decisions as authority. Compare the last successful run with the proposed path. A job that ran Docker over SSH tells you little about the runner's local capabilities. Look for an existing owner before adding resources, states, credentials or services.

## Select and extend

Use the relevant files in the [composition guide](references/composition.md). These are editable pieces. Preserve working interfaces, resource addresses and state. Extend the pieces or design a different combination when requirements exceed an example. Check current provider schemas and authoritative platform documentation for unfamiliar behavior.

- [Terraform](references/terraform.md) covers existing resources, new provisioning, state, identities and provider-specific choices.
- [Kubernetes](references/kubernetes.md) covers workloads, routing, storage, permissions, migration and rollout.
- [Pipelines](references/pipelines.md) covers CI selection, runner compatibility, reusable release steps and verification.

[Prepare Environment](../coding-prepare-environment/SKILL.md) owns placement and defaults. Follow explicit platform choices. Keep client identifiers, secrets and deployment permissions out of reusable examples. A reference supplies techniques and conventions. It grants no authority to copy credentials or activate operations.

## Verify the outcome

Check the effective CI entrypoint, trigger and runner, then the intended Terraform actions, artifact digest and rendered destination together. Use the [local release check](references/composition.md#check-a-release) where applicable. A disabled resource or empty plan can leave a requirement unfulfilled. Check what changes on a second run and what survives failure. For authorized releases verify the deployed digest, routing, TLS, dependencies and a real consumer action. Recheck a fresh consumer if onboarding changed after the pilot.

Explain the path in terms the operator uses. State what happens on the next push or apply, what you observed, remaining gaps and who owns any manual action. Separate local checks, live observation and actual deployment. Continue authorized work. Writing files alone never authorizes publishing, provisioning, state migration, DNS changes or cluster writes.
