# Safe VS Code task adoption proof

Run `proof/run.sh` from the repository root. The check calls the public generator against disposable projects, inspects task file bytes and dependencies, and runs an emitted Python command from its configured working directory. It exercises A1–A4. It does not open VS Code or start the user's services.
