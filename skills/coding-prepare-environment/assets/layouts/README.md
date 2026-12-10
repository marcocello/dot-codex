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

Each component owns its source, dependencies, build, tests, and component-specific setup or utilities. `deployments/` selects and connects components for each environment; genuinely shared deployment helpers can remain there. Docker services and source components need not map one-to-one: a component may run setup jobs, and an assembly may use standard database images.

The examples use `local` and `prod` as environment names. Preserve an existing `dev` environment or another accepted name, including the web/API starter's `dev`. Optional README files, containers, VS Code tasks, Python environments, and deployment files are created only when needed by authorized work. Keep credentials, supplied private data, dependencies, and generated artifacts out of Git according to the owning skill's policy.
