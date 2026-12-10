# Runnable layout assets proof

Run `proof/run.sh` from the checkout with Python and Docker Compose. The proof generates disposable projects and exercises the worker through its host and container entry points. It queries both mixed assemblies through the website, exercises the optional workflow in an isolated runtime, and uses the existing web/API smoke check. It checks generated layouts, task commands, Git visibility, and preservation of an existing destination.

The proof uses supplied fixtures and disposable local images and volumes. It does not publish images, provision cloud services, or launch VS Code.
