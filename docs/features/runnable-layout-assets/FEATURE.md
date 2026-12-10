# Runnable assets for repository layouts

A developer can generate an example that matches each documented layout and run it from a clean directory.

- A1. `--layout single-service` generates one import worker with component-owned source, tests, and build files. The documented host and Compose commands turn a sample CSV into the expected JSON.
- A2. `--layout mixed-components` generates a website, its separate widget and gateway sources, a retrieval API, and an optional workflow example. Compose serves the widget and connects its gateway to retrieval through the website. A production assembly can run the same app with supplied images.
- A3. The web/API selection and the default selection produce the existing React/FastAPI scaffold. The combined app still saves and reads back a note.
- A4. Each generated layout includes instructions and task definitions for its local run path. Generation refuses a populated destination and keeps generated state and private files out of Git.
