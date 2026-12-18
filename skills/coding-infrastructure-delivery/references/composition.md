# Compose a release

Start with the user's operating model. Select the smallest useful combination and extend its interfaces where the project differs. Keep actual files in the chosen project, independently usable outside the skill. Copy into empty destinations. For existing roots compare and merge deliberately, preserving addresses, secrets, state and active entrypoints.

## Choose ownership

| Situation | Start from | Resolve before activation |
|---|---|---|
| A team already owns the platform | Use published nonsecret identifiers, or [existing Azure lookups](../assets/terraform/azure/existing.tf) in an application root | Verify both the registry and cluster for each environment. Avoid data sources that expose credentials to state when outputs suffice. |
| A new platform needs dedicated resources | [AKS and registry](../../coding-prepare-environment/assets/azure-aks) or [DigitalOcean components](../assets/terraform/digitalocean) | Decide state boundaries, network access, identity, cost, recovery and the consumer of each output. |
| Separate environments use different owners | Compose each independently. Keep the same release interface where possible. | Compare actual cluster identifiers, credentials, data and branch policies separately. Never silently point a dedicated deployment at a shared cluster. |
| Every developer should add services independently | Use an existing platform contract, versioned CI steps and per-service inputs. | Test another project from scratch. Account for namespace creation, grants, branch rules, private pulls and any human step. Pre-created namespaces alone demonstrate repeat releases. |

## Assemble a project

1. Choose [Terraform files](terraform.md) for missing capabilities. An application consuming an existing cluster may only need a read-only lookup. Use a separate root for resources the platform owns. [delivery.tf](../assets/examples/delivery.tf) combines the Azure lookup with branch, namespace and repository inputs. For other platforms, adapt the output to the same fields. A kubeconfig context is a local alias. Match the exact `server` URL and context from the approved kubeconfig, including port and private DNS choice. The example uses a public AKS name. Check identity independently.
2. Copy [application](../assets/kubernetes/application) to `deployments/dev/k8s` and [pipelines](../assets/pipelines) to `pipelines`. Use the real environment name. Choose one CI entrypoint as described in [pipeline patterns](pipelines.md). Remove unused examples from the copy. Keep the base when an overlay references it.
3. For an internal HTTP service use `base`. It expects a numeric non-root image serving port 8080 with a working `/health`. For HTTPS ingress use `public` and configure the controller, hostname, certificate and DNS owner. For a stateful service use `extended`. The same image must accept `migrate` and `worker` arguments. Prepare the separate `database` and `database-migration` Secrets and a suitable default storage class. Review the [workload limits](kubernetes.md) before extending it.
4. Save the selected nonsecret Terraform output in `deployments/dev/target.json` or map existing operator inputs to the [example](../assets/examples/target.json). Use only the named output from an authorized environment, for example `terraform output -json delivery`. Never distribute a whole state or plan. Compare the app copy to the platform output after changes. Keep credentials and approval policy outside the application.

## Check a release

Use Python 3 with PyYAML 6 and kubectl with Kustomize. Review any external resources referenced by a project before rendering. The bundled overlays use local files only. In a disposable copy with the example target, run from the project root.

```bash
python3 pipelines/release.py --directory deployments/dev/k8s/base \
  --target deployments/dev/target.json --branch integration \
  --image "registry.example.invalid/orders/api@sha256:$(printf '%064d' 1)"
```

This checks local wiring with a synthetic digest. Substitute the build result for a real candidate. Compare with the independent platform output using `--platform path/to/delivery.json` or set the job variable `PLATFORM_OUTPUT` to that file path. Without it the checker only sees the application target. Check the first release and a repeat for the same service. Try an unrelated service and a wrong branch. A local pass cannot verify the effective CI configuration, credentials, controller, storage binding or application.

Only after separate approval, the release job uses `--apply --smoke https://...`. For a cluster-internal check use `http://api.dev-orders.svc/health` from a runner with cluster DNS and network access. The command checks the context and API address, creates a fresh migration Job and waits for completion before applying other resources. It then waits for each rollout and reads back the Deployment image. Use `--check-context --smoke URL` to verify local kubeconfig settings without a write. A failing migration stops rollout. A later failure may leave partial changes. Check running digests, data, traffic and application behavior separately. Revert to a previous digest only when compatible with the database. Test data restoration separately before a destructive migration.

## Extend a second consumer

Keep the shared implementation unchanged for a second API. Give it its own reviewed target file, namespace and image repository. Use `base` for one workload or `extended` for a process that also runs a worker and a database migration. A second environment can use a different branch and platform. Pass that environment to the shared command from its own CI job. Change the CI environment, approval policy, credential scope and concurrency key together. Keep the environment decision in the project pipeline.

For example, a protected branch called `candidate` can select `deployments/staging/target.json` through `bash pipelines/deliver.sh staging "$CI_COMMIT_BRANCH" "$CI_COMMIT_SHA"` in GitLab. The target must also name `candidate`. An unapproved branch must never receive publishing credentials. Configure the external guard before enabling the trigger. A scheduled worker without HTTP needs a different consumer check, such as a completed run and a verified record. Do not invent a web service to fit the example.
