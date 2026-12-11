# Repository starter folders

## Select a layout

Use the [layout guide](../assets/layouts/README.md) to identify the project shape first. Select a bundled starter when its stack and components fit.

| Starter | Folder relative to the installed `skills/` directory |
| --- | --- |
| Standalone FastAPI | [`coding-python-backend/assets/fastapi`](../../coding-python-backend/assets/fastapi/) |
| Standalone React/Vite | [`coding-frontend/assets/react-vite`](../../coding-frontend/assets/react-vite/) |
| Python import worker | [`coding-prepare-environment/assets/single-service`](../assets/single-service/) |
| Website, widget, gateway, and retrieval API | [`coding-prepare-environment/assets/mixed-components`](../assets/mixed-components/) |
| React, FastAPI, and PostgreSQL | [`coding-prepare-environment/assets/react-fastapi`](../assets/react-fastapi/) |
| Azure AKS with a separate container registry root and `prod-terraformstate/` bootstrap | [`coding-prepare-environment/assets/azure-aks`](../assets/azure-aks/) |

Set `template` to the selected folder and `project` to a new path whose parent already exists. Copy the full folder, including hidden files.

```sh
template="${CODEX_HOME:-$HOME/.codex}/skills/coding-prepare-environment/assets/single-service"
project="/absolute/path/to/new/project"
mkdir "$project" && cp -R "$template/." "$project/"
```

In the copied project, follow `docs/README.md` for setup, run commands, and available VS Code tasks. Run setup in the copied project so dependencies, credentials, and runtime state stay outside the template.

## React and FastAPI

The web/API starter contains a replaceable notes example in `backend/` and `frontend/app/`. The root `.venv` appears when you set up Python dependencies.

### Run the copied starter

From the copied repository root:

    python3 deployments/local/setup.py
    docker compose --env-file deployments/local/.env -f deployments/local/compose.base.yaml -f deployments/local/compose.yaml up --build -d --wait
    python3 deployments/local/smoke.py

Open http://127.0.0.1:8080. VS Code's `fullstack` task runs the same setup and Compose startup. The setup script creates deployments/local/.env once with mode 0600 and preserves it on subsequent runs. Stop the stack with `containers:down` and keep the database volume. The optional `fullstack:host` task starts both host servers for hot reload.

Use disposable or development data for the smoke check. It verifies the frontend, API readiness, validation failure, and a saved note through the web entry point. Restart the stack and read back the same note when proving persistence across startup.

Run bash backend/check.sh and bash frontend/app/check.sh. Install the locked Playwright browser, then run npm run test:e2e from frontend/app against the running stack. The browser test covers persistence and failed saves. The component scripts and VS Code tasks use the component working directories.

### Deployment assets

This starter's `deployments/local/compose.yaml` runs the application locally; its name does not make it the remote dev environment. The local assembly is under `deployments/local/`; dev and prod each contain `tf/` and `k8s/`. Adapt the [environment infrastructure reference](../assets/environment-infrastructure/README.md) for dev and prod. Select the provider before creating provider-specific resources and report pending configuration. Preserve a working production Compose path where it is still used until migration is authorized; identify it as an exception. During a read-only review, report the differences without creating files.

The starter includes a manual Azure pipeline in `pipelines/` for build, image publication, migration and Kubernetes rollout. Configure its environment groups and service connection as described in `pipelines/README.md`. The Terraform and pipeline assets require target-specific settings and separate authorization before provisioning or deployment. Local validation does not prove a Kubernetes rollout. Keep existing CI in place until migration is authorized.

The shared Compose base is deployments/local/compose.base.yaml. Local and production-like preview overlays live in deployments/local/compose.yaml and deployments/local/production-preview/compose.yaml. Invoke Compose with an explicit --env-file and both files. Relative build contexts and Caddy mounts resolve from deployments/local/, the first Compose file's directory. The backend and frontend Dockerfiles stay with their components. The frontend image receives the selected Caddyfile at runtime through the environment overlay.

The production setup command is python3 deployments/local/setup.py --environment prod. It creates deployments/local/production-preview/.env with a generated database password and blank deployment values. The operator must set the domain and authentication values before running the production Compose pair. Publishing or rolling out requires authorization.

The Kubernetes templates live under deployments/prod/k8s. Render them locally with deployments/local/render_k8s.py and explicit image, domain, namespace, release, ingress class, and output flags. An environment without manifests fails before creating output. Review deployment order in deployments/prod/k8s/README.md. Rendering does not contact a cluster.

### Optional GitHub Actions workflow

For a project that uses GitHub Actions, copy the [workflow file](../assets/ci/github-actions/web-api/ci.yml) from the skill into the copied web/API project. From that project's root, run:

```sh
mkdir -p .github/workflows
cp -n "${CODEX_HOME:-$HOME/.codex}/skills/coding-prepare-environment/assets/ci/github-actions/web-api/ci.yml" .github/workflows/ci.yml
```

## Brownfield adoption

Inspect existing component paths, package managers, lockfiles, task labels, env loading, data, deployment commands, and CI. For a preparation request, adapt the applicable assets in place. Add or repair local Compose, production packaging, and their run paths as needed. Use a temporary reference copy if useful. Preserve private env values, existing data, and unrelated work. Repeat preparation and verify that the second pass leaves the setup unchanged.

## Maintainer verification

Run the [direct-copy proof](../../../docs/features/copyable-starter-folders/PROOF.md) when changing a starter folder. For runtime changes, run the skill's affected unit tests and the [layout proof](../../../docs/features/runnable-layout-assets/PROOF.md) or [standalone web proof](../../../docs/features/standalone-web-starters/PROOF.md) as applicable.
