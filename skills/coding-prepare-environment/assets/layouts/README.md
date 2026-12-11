# Repository layout examples

Choose the structure from the project objective, component ownership, and how the work runs and ships. The trees show the files in the bundled starter folders. The guides explain how to adapt that structure to other stacks and existing repositories.

| Situation | Layout | Starter |
| --- | --- | --- |
| One API | [Single service](single-service.md) | [Standalone FastAPI](../../../coding-python-backend/assets/fastapi/docs/README.md) |
| One browser application | [Single service](single-service.md) | [Standalone React/Vite](../../../coding-frontend/assets/react-vite/docs/README.md) |
| One bot or worker | [Single service](single-service.md) | [Python CSV import worker](../single-service/docs/README.md) |
| A browser app and an API | [Web and API](web-api.md) | [React, FastAPI, and PostgreSQL](../react-fastapi/docs/README.md) |
| A website plus separate integrations, APIs, or workflows | [Mixed components](mixed-components.md) | [Website, widget and gateway, retrieval API, and optional n8n workflow](../mixed-components/docs/README.md) |
| Several applications with independent release or setup paths | [Multiple projects](multiple-projects.md) | Select one starter or guide per project. |

Use the [starter guide](../../references/scaffold.md#select-a-layout) to copy the selected folder to a new project.

Each component owns its source, dependencies, build, tests, and component-specific setup or utilities. `deployments/` selects and connects components for each environment. Docker services and source components need not map one-to-one: a component may run setup jobs, and an assembly may use standard database images.

For full-stack preparation and alignment reviews, target Docker Compose for `local` and Terraform plus Kubernetes for both `dev` and `prod`. Use `staging` only when applicable. An explicit project-specific platform override takes precedence. Keep non-local infrastructure under its environment:

```text
deployments/
  local/
  dev/
    tf/
    k8s/
  staging/
    tf/
    k8s/
  prod/
    tf/
    k8s/
```

Use the [Terraform and Kubernetes reference assets](../environment-infrastructure/README.md) for dev and prod, adapted to the workloads and selected provider. A review must identify missing dev or prod configuration even if an existing server uses Compose. Preserve the current runtime and state until migration is authorized. Do not provision cloud resources or create empty folders to satisfy the tree. Resolve ambiguous targets before assigning an existing server; `server` is not itself an environment. Keep feature-specific proof fixtures with their proof. Keep credentials, supplied private data, dependencies, and generated artifacts out of Git according to the owning skill's policy.

For this default, put local Compose and its helpers under `local/`, and use `tf/` and `k8s/` as the contents of `dev/` and `prod/`. Account explicitly for shared and legacy deployment files that cannot be moved without breaking callers. The bundled web/API starter includes Azure Terraform and a manual Azure pipeline; configure and review them for the target before use.

For full-stack delivery, also target Azure Pipelines. Adapt the [pipeline assets](../../../coding-infrastructure-delivery/references/pipelines.md) to the components and release path. Report missing Azure configuration even when another CI system exists, unless the user explicitly chose that system for the project. Preserve existing pipelines until migration is authorized. Reference pipelines can publish or deploy on a manual run; do not activate or run them without authorization.
