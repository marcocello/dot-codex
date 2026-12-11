# Non-local environment infrastructure reference

Adapt `tf/` and `k8s/` into each selected non-local `deployments/<environment>/`. The Terraform root is an Azure starting point; use the DigitalOcean starter or another provider's configuration when appropriate. Give every root a distinct state key and preserve any existing state ownership. Use the Azure disk PV/PVC templates only when Azure Disk and static persistent volumes fit the selected workload; provide matching disk size and access settings, and do not overwrite hand-managed manifests with generated output.

The Kubernetes manifests are generic deployment, service and ingress examples. Replace the image, port, health paths, host, ingress class, TLS secret, resources and secret reference to match the application and cluster. Add only the real workloads, jobs and persistence the application needs. Never copy credentials, infrastructure identifiers, application-specific environment values or live Secrets from a reference. Use an external secret manager or an operator-provided Secret.

These are scaffolds, not deployable releases. Validate Terraform without configuring a live backend, render and validate manifests against the selected cluster when authorized, and review state, images, ingress, data and security before any apply. Copying these files does not authorize provisioning or deployment.
