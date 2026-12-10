# Mixed components

This example looks up visitor information from bundled sample data. The website serves the page. The widget and PHP gateway belong to `ask-assistant/` and are copied into the website image. The gateway queries the separate `retrieval-api/` service. `n8n-workflows/` owns an optional workflow that uses the same API.

## Local run

From the repository root, run:

```sh
docker compose -f deployments/compose.yaml -f deployments/local/compose.yaml up --build -d --wait
```

Open `http://127.0.0.1:8080` and look up `hours`. The page displays `Open Monday to Friday.` A command-line check exercises the same gateway:

```sh
curl -fsS 'http://127.0.0.1:8080/ask.php?q=hours'
docker compose -f deployments/compose.yaml -f deployments/local/compose.yaml down
```

Set `WEB_PORT` when the default is in use. In VS Code, run `local:start` and `local:stop`.

## Optional workflow

Run `workflow:sample` in VS Code or use:

```sh
docker compose -f deployments/compose.yaml -f deployments/local/compose.yaml run --rm workflows
```

The command imports and executes the workflow in a disposable n8n container. It prints a result containing the same visitor hours. Stop the local stack afterward. The workflow runner uses no shared n8n instance or credentials.

## Image-based run

Build or obtain both release images. The website build needs the repository root as its context because it packages files from two components:

```sh
docker build -f website/Dockerfile -t layout-website:demo .
docker build -t layout-retrieval:demo retrieval-api/
WEBSITE_IMAGE=layout-website:demo RETRIEVAL_IMAGE=layout-retrieval:demo \
  docker compose -f deployments/compose.yaml -f deployments/prod/compose.yaml up -d --wait
```

Use the same image settings and Compose files with `down` to stop it. The image-based assembly binds to loopback. Select ingress, access control, and production data policies for the actual project before exposing it.
