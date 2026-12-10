# Copyable repository starter folders

Use checked-in folders to start a combined web/API app, standalone FastAPI API, standalone React/Vite app, import worker, or mixed-component project. The setup guides give the source path and copy command.

- Copy a starter into a new directory without running the harness copier. The copy contains the project's source, configuration, dotfiles, lockfiles, and setup guide as applicable. The command preserves existing destinations.
- Keep optional GitHub Actions CI outside the combined web/API template. An operator can add the workflow by copying its file into the project's workflow directory.
- Preserve the existing scaffold CLI for callers that already use it. Its default and opt-in CI outputs match the corresponding direct-copy workflows.
