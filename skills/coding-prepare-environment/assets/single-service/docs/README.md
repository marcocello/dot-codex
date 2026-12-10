# Single-service import worker

The worker reads an inventory CSV with `name,quantity` columns and emits a JSON array. Python 3.10 or later is sufficient. The worker exits when the import completes. Invalid input leaves an existing output file intact.

From the project root, run:

```sh
python3 import-worker/src/import_worker.py import-worker/tests/fixtures/items.csv --output .local/items.json
python3 -m unittest discover -s import-worker/tests
```

Open `.local/items.json` to see the two imported items. In VS Code, run `import:sample` to save the same file. Run `import:container` or the command below to print the result from a disposable container:

```sh
docker compose -f deployments/local/compose.yaml run --rm --build --quiet-build -T import-worker
```

For a scheduled deployment, build the image from `import-worker/` and mount your input as read-only. Pass the container path to the CSV. Collect stdout or use `--output` with a writable data mount.
