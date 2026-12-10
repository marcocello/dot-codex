# Standalone React and Vite

This frontend uses React, TypeScript, Vite, Tailwind, and a shadcn-compatible component configuration. The sample packing list keeps its data in browser memory for the current page. It runs without a backend.

## Run locally

Use Node 22.12 or later and npm. The `.nvmrc` in `frontend/` selects Node 22. From the generated project root:

```sh
cd frontend
npm ci
npm run dev
```

Open `http://127.0.0.1:5173`, add an item, and mark it packed. In VS Code, run `web:install` once and then `web:start`. Use `web:check` to type-check and build. Stop the server with Ctrl+C or **Tasks: Terminate Task**.

## Check and build

From `frontend/`, run `npm run build` for the production bundle. To run the browser test, start the app in another terminal, then run:

```sh
npx playwright install chromium
npm run test:e2e
```

Set `BASE_URL` to test an alternative run URL. The default is `http://127.0.0.1:5173`.

From the project root, build and run the static image:

```sh
docker build -t standalone-web:local frontend
docker run --rm -p 127.0.0.1:8080:80 standalone-web:local
```

Open `http://127.0.0.1:8080`. The image serves the production bundle with Caddy and returns the app shell for client-side routes. Stop the container with Ctrl+C.
