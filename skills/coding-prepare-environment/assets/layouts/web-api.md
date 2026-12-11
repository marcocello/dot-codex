# Web and API

Copy the [runnable notes starter](../react-fastapi/) folder into a new project.

For a browser application and a separate API, `frontend/` and `backend/` can represent the actual applications. The bundled React/FastAPI scaffold uses:

```text
web-api/
├── .vscode/
│   ├── extensions.json
│   ├── settings.json
│   └── tasks.json
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes.py
│   │   ├── __init__.py
│   │   ├── db.py
│   │   ├── log.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── settings.py
│   ├── migrations/
│   │   ├── versions/
│   │   │   └── 0001_create_notes.py
│   │   ├── env.py
│   │   └── script.py.mako
│   ├── tests/
│   │   ├── test_api.py
│   │   └── test_logging.py
│   ├── .dockerignore
│   ├── .python-version
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── check.sh
│   ├── pyproject.toml
│   └── uv.lock
├── deployments/
│   ├── dev/
│   │   ├── k8s/
│   │   │   ├── README.md
│   │   │   ├── backend-service.json
│   │   │   ├── backend.json
│   │   │   ├── db-service.json
│   │   │   ├── db.json
│   │   │   ├── ingress.json
│   │   │   ├── migrate.json
│   │   │   ├── web-config.json
│   │   │   ├── web-service.json
│   │   │   └── web.json
│   │   └── tf/
│   │       ├── .terraform.lock.hcl
│   │       ├── README.md
│   │       └── main.tf
│   ├── local/
│   │   ├── production-preview/
│   │   │   ├── .env.example
│   │   │   ├── Caddyfile.production
│   │   │   └── compose.yaml
│   │   ├── .env.example
│   │   ├── Caddyfile
│   │   ├── compose.base.yaml
│   │   ├── compose.yaml
│   │   ├── render_k8s.py
│   │   ├── setup.py
│   │   └── smoke.py
│   └── prod/
│       ├── k8s/
│       │   ├── README.md
│       │   ├── backend-service.json
│       │   ├── backend.json
│       │   ├── db-service.json
│       │   ├── db.json
│       │   ├── ingress.json
│       │   ├── migrate.json
│       │   ├── web-config.json
│       │   ├── web-service.json
│       │   └── web.json
│       └── tf/
│           ├── .terraform.lock.hcl
│           ├── README.md
│           └── main.tf
├── docs/
│   └── README.md
├── frontend/
│   └── app/
│       ├── src/
│       │   ├── components/
│       │   │   └── ui/
│       │   │       └── button.tsx
│       │   ├── lib/
│       │   │   ├── api.ts
│       │   │   └── utils.ts
│       │   ├── App.tsx
│       │   ├── main.tsx
│       │   └── styles.css
│       ├── tests/
│       │   └── notes.spec.ts
│       ├── .dockerignore
│       ├── .nvmrc
│       ├── Dockerfile
│       ├── check.sh
│       ├── components.json
│       ├── index.html
│       ├── package-lock.json
│       ├── package.json
│       ├── playwright.config.ts
│       ├── tsconfig.json
│       └── vite.config.ts
├── pipelines/
│   ├── README.md
│   ├── azure-pipelines.yml
│   └── release.sh
└── .gitignore
```

For a project that uses GitHub Actions, copy the [optional workflow](../../references/scaffold.md#optional-github-actions-workflow) into `.github/workflows/ci.yml`.

API commands run from `backend/`. Browser package commands run from `frontend/app/`. Follow the [starter guide](../../references/scaffold.md#react-and-fastapi) for setup, commands, and environment loading.

A project can instead use root `api/` and `web/` components when that is established or selected. Keep manifests, Dockerfiles, tests, and component utilities with the selected applications. Add a root `worker/` only for a real separate worker responsibility; do not nest unrelated services under `backend/` solely because they run server-side.

Deployment configuration wires the API, browser application, database image, and environment settings. Verify the public browser-to-API journey and saved result as well as individual process readiness. A single full-stack framework can remain one application when it owns both presentation and server logic.
