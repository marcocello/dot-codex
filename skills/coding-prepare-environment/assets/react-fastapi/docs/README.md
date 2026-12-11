# React + FastAPI starter

This starter contains a React/Vite frontend, a FastAPI backend, PostgreSQL, and Caddy. The notes screen demonstrates a browser-to-database round trip.

## Layout

- backend/app contains the FastAPI application. Backend package files, migrations, tests, and Dockerfile stay in backend.
- frontend/app contains the React application, its package files, tests, and Dockerfile.
- deployments/local/compose.base.yaml defines the shared services. deployments/local holds the local Compose stack, helpers, and a production-like Compose preview. deployments/dev and deployments/prod each hold Azure Terraform and Kubernetes manifests.
- deployments/prod/k8s contains optional Kubernetes templates. deployments/local/render_k8s.py renders them locally.
- docs contains shared documentation; .vscode contains the local run tasks.
- .venv appears at the root after backend setup. It is ignored by Git.

For GitHub Actions, copy the optional workflow from the enclosing skill's `assets/ci/github-actions/web-api/ci.yml` to `.github/workflows/ci.yml` in this project.

## Start locally

Install Python 3.10 or later and Docker with Compose 2.24.4+. From the project root, run:

    python3 deployments/local/setup.py
    docker compose --env-file deployments/local/.env -f deployments/local/compose.base.yaml -f deployments/local/compose.yaml up --build -d --wait
    python3 deployments/local/smoke.py

Open http://127.0.0.1:8080. In VS Code, run `fullstack` to prepare the settings and start the same stack. The private deployments/local/.env file is created once and preserved on subsequent runs. The smoke check writes a note. Use disposable or development data.

To stop containers and retain the database volume, use the same Compose prefix followed by `down`, or run `containers:down` in VS Code. Set `WEB_PORT` and `DB_PORT` in `deployments/local/.env` to select other host ports. The smoke check reads the port from the running Compose service. It also accepts an explicit URL.

Host Python derives the database URL from `DB_PORT` and `POSTGRES_PASSWORD` unless `DATABASE_URL` is set. If you reuse an environment file from an older scaffold, remove its generated `DATABASE_URL` line to use port derivation. Keep an intentionally configured database URL.

### Optional host development

For host hot reload, also install Python 3.13, uv, and Node 22.12+. Stop the complete Compose stack first. In VS Code, run `fullstack:host`, or use these commands from the project root:

    python3 deployments/local/setup.py
    UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --project backend --frozen
    npm --prefix frontend/app ci
    docker compose --env-file deployments/local/.env -f deployments/local/compose.base.yaml -f deployments/local/compose.yaml up -d --wait db
    (cd backend && ../.venv/bin/python -m alembic upgrade head)
    (cd backend && ../.venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000)

In a second terminal, run npm --prefix frontend/app run dev and open http://localhost:5173. Terminate both host servers when finished, then stop the database with `containers:down`.

## Check changes

    bash backend/check.sh
    bash frontend/app/check.sh

Install Chromium and run npm run test:e2e from frontend/app while the container stack is running. The tests cover saved state and an unsuccessful save. The backend check runs Ruff and pytest; the frontend check runs TypeScript and the production build.

## Production-like preview and Kubernetes

For a production-like Compose preview, run python3 deployments/local/setup.py --environment prod. Edit the private deployments/local/production-preview/.env to set SITE_ADDRESS, DEPLOY_USER, and DEPLOY_PASSWORD_HASH. The preview publishes HTTPS through Caddy and does not publish database or API ports:

    docker compose --env-file deployments/local/production-preview/.env -f deployments/local/compose.base.yaml -f deployments/local/production-preview/compose.yaml config --quiet
    docker compose --env-file deployments/local/production-preview/.env -f deployments/local/compose.base.yaml -f deployments/local/production-preview/compose.yaml up --build -d --wait

The Caddy login is a shared private-demo gate. Add application accounts and authorization before opening public registration. Record an immutable release revision and test database restores before upgrades. Do not use down -v with data you need.

Kubernetes rendering does not contact a cluster. Run python3 deployments/local/render_k8s.py with explicit image, domain, namespace, release, ingress class, and output flags. Follow deployments/prod/k8s/README.md for the release order. Configure the Azure roots and the manual pipeline using deployments/dev/tf/README.md, deployments/prod/tf/README.md, and pipelines/README.md. Cluster deployment and registry publication require separate authorization.
