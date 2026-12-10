# Standalone starter proof

Run `proof/run.sh` from the checkout with Python, uv, Node 22.12 or later, and Docker. It creates separate disposable projects. It runs their generated task commands, sends HTTP requests to host and container FastAPI, and runs browser tests against the static React container. It checks component placement, Git visibility, task working directories, the populated-destination guard, and the default selection.

The proof uses loopback ports and unpublishes disposable containers at the end. It needs no database, application credentials, or remote deployment.
