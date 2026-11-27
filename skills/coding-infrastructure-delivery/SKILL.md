---
name: coding-infrastructure-delivery
description: Prepare or review coherent Terraform, Kubernetes, and CI/CD configurations for application delivery, with Azure and DigitalOcean patterns. Use for infrastructure, release pipelines, or deployment configuration; operational incidents remain with runtime operations.
---

# Infrastructure delivery

Use the existing project and user-selected references as authority. Before writing, identify the actual frontend and backend runtimes, environment, provider, state and DNS owners, cluster, registry, release trigger, and any fixed project conventions. Inspect the relevant examples and existing configuration together. Ask only for consequential decisions that cannot be resolved from context; keep user decisions distinct from recommendations.

Build one coherent path from source through build, artifact, infrastructure, routing, secrets, and the running application. Carry hosting and release decisions across Terraform, Kubernetes, DNS and pipelines, including concurrent work. Check actual framework requirements before selecting a hosting template. A reference project is a pattern, not permission to reproduce its resources, identifiers, secrets, destructive commands or deployment triggers. Preserve existing state roots and resource addresses; handle address changes through an explicitly authorized migration.

Read only the relevant pattern:

- Terraform on Azure or DigitalOcean: [Terraform patterns](references/terraform.md), including the provider starters bundled with this skill.
- Kubernetes and rollout: [Kubernetes patterns](references/kubernetes.md).
- Build, publish, and deployment automation: [Pipeline patterns](references/pipelines.md).

For another provider or CI platform, inspect the existing project and authoritative provider documentation, adapt the same ownership and verification approach, and state what remains unverified. Never assume a cloud feature, pricing, or compatibility from another provider.

## Verify and hand off

Check the adapted configuration for actual selected resources, cross-file consistency, references, ownership, credentials and release activation. Distinguish formatting/schema and mocked tests from an authorized real plan, and both from a deployed user journey. A disabled resource can be useful in a draft, but prominently identify what an apply would and would not create. A passing no-op plan is not proof of the intended infrastructure. When deployment is authorized, verify the target rollout and the user-facing path, including DNS, TLS and API connectivity when applicable. Clearly report remaining placeholders and the next activation owner.

Writing configurations does not authorize publishing, applying, mutating cloud resources, changing DNS or cluster state, or migrating state. Never place real secrets in templates, logs, source control, or chat; follow the selected secret management approach. Confirm the target and applicable authorization before external mutation.
