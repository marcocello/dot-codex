# Standalone FastAPI and React/Vite starters

Developers can generate a backend or a browser application independently from the existing scaffold command.

- A1. `--layout fastapi` generates a locked Python project with only a backend. The documented host and container commands expose health, readiness, and a validated JSON example without requiring a database or frontend.
- A2. `--layout react-vite` generates a locked React, Vite, Tailwind, and shadcn starter with only a frontend. The development server and static container run independently. A user can add and complete an item without an API.
- A3. Each starter has run instructions, component-owned dependencies and build files, and VS Code tasks for install, start, and check. Git sees source, tests, and lockfiles and ignores generated or private state.
- A4. Existing scaffold selections and the web/API default remain available. The generator keeps its empty-destination guard.
