# Safe VS Code task adoption

A developer preparing an existing project can inspect task changes before writing them. The generator reuses matching tasks and preserves project-specific task configuration.

- A1. With `--dry-run`, the generator reports the same additions, replacements, or reuse as an apply run. It leaves the task file and its parent directory untouched.
- A2. A task with the same execution settings can retain its existing label. Generated dependencies refer to that label. A developer can also select a complete existing startup task by label.
- A3. Applying changes preserves unrelated task definitions and their JSONC comments. Repeating the same command leaves the file byte for byte unchanged.
- A4. If the Python entry point cannot be inferred, the generator asks for an explicit command or existing task label and leaves the task file untouched.
