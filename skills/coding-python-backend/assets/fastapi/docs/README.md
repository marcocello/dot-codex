# Standalone FastAPI

This API has health and readiness endpoints and a validated JSON example. It runs without a database, credentials, or frontend.

## Run locally

Use Python 3.13 and uv. Start from the generated project root:

```sh
export UV_PROJECT_ENVIRONMENT="$PWD/.venv"
cd backend
uv sync --frozen
uv run --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open `http://127.0.0.1:8000/docs` or run:

```sh
curl -fsS http://127.0.0.1:8000/api/ready
curl -fsS http://127.0.0.1:8000/api/echo -H 'Content-Type: application/json' --data '{"message":"Hello"}'
```

In VS Code, run `api:start`. Use `api:install` to install dependencies separately and `api:check` to run pytest. Stop the server with Ctrl+C or **Tasks: Terminate Task**. The host command enables reload and logs through Uvicorn.

## Check and build

From `backend/` with the same `UV_PROJECT_ENVIRONMENT`, run `uv run --frozen ruff check .` and `uv run --frozen pytest -q`. Source, tests, and the dependency lock belong to `backend/`.

From the project root, build and run the runtime image:

```sh
docker build -t standalone-api:local backend
docker run --rm -p 127.0.0.1:8000:8000 standalone-api:local
```

Stop the host server first if it uses port 8000. The container runs without reload as a non-root user and checks `/api/ready`. Readiness currently reports that the running app accepts requests. When adding a dependency such as a database, include it in the readiness check.
