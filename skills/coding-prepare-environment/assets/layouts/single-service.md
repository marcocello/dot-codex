# Single service

The [runnable import worker](../single-service/) includes sample CSV data, host and Docker commands, and VS Code tasks. Copy the full folder into a new project.

The same one-component layout supports the [standalone FastAPI](../../../coding-python-backend/assets/fastapi/) starter under `backend/` and the [standalone React/Vite](../../../coding-frontend/assets/react-vite/) starter under `frontend/`.

Use one component for a standalone API, browser app, bot, or worker. These trees show the files generated for each starter.

## Import worker

```text
single-service/
├── .vscode/
│   └── tasks.json
├── deployments/
│   └── local/
│       └── compose.yaml
├── docs/
│   └── README.md
├── import-worker/
│   ├── src/
│   │   └── import_worker.py
│   ├── tests/
│   │   ├── fixtures/
│   │   │   └── items.csv
│   │   └── test_import.py
│   ├── .dockerignore
│   ├── Dockerfile
│   └── pyproject.toml
└── .gitignore
```

The worker's parser, package dependencies, tests, build, and diagnostics belong to `import-worker/`. Deployment files choose mounts, images, environment configuration, and persistent storage. Add containers and environment directories only when the selected runtime needs them. Host Python setup can create an ignored root `.venv/`.

An existing `backend/` component is equally valid. A Node bot would keep its `package.json`, lockfile, and source inside its component instead of adding a Python manifest. Do not create `frontend/` or a second service merely to fit a conventional tree.

Verify the documented working directory, package entrypoint, and ordinary start/stop path. Starting a process alone does not establish that the worker processed and saved a result.

## FastAPI

```text
fastapi/
├── .vscode/
│   └── tasks.json
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py
│   ├── tests/
│   │   └── test_api.py
│   ├── .dockerignore
│   ├── .python-version
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── uv.lock
├── docs/
│   └── README.md
└── .gitignore
```

## React/Vite

```text
react-vite/
├── .vscode/
│   └── tasks.json
├── docs/
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── ui/
│   │   │       └── button.tsx
│   │   ├── lib/
│   │   │   └── utils.ts
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── styles.css
│   ├── tests/
│   │   └── packing.spec.ts
│   ├── .dockerignore
│   ├── .nvmrc
│   ├── Caddyfile
│   ├── Dockerfile
│   ├── components.json
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   ├── playwright.config.ts
│   ├── tsconfig.json
│   └── vite.config.ts
└── .gitignore
```
