---
name: coding-prepare-environment
description: "Determine project objectives, component and repository boundaries, and startup paths. Select matching layout guides and runnable starters for new projects or adapt existing projects in place. Own alignment checks and VS Code local run tasks."
---

# Prepare Environment

Read [Coding writing](../../docs/harness/coding/writing.md) once per task and apply it to specifications, proof, reports, and human interaction.

Purpose: own repository layout, structure alignment, and setup policy so other skills and AGENTS.md refer to one source of truth. Domain skills own structure inside applications.

The coding lifecycle skills own routing, acceptance, execution, and completion. Prepare only the environment needed for that work; setup does not require its own feature package or review.

Apply the kernel's end-to-end journey to the operator's setup: connect the starting environment, setup/run commands and working directories, required connections, durable output location, and verification into one usable sequence. Investigate a supported alternative when a missing local dependency obstructs that sequence; do not stop at a dependency list or impose a new environment by default. Distinguish commands actually verified from proposed steps. For authorized setup, prepare the necessary local pieces and verify the normal entrypoint as far as access permits; a collection of individually valid scripts is not evidence that the operator journey works.

## Caller Contract

- Use this skill before building a new full-stack web app, for repository structure selection or alignment review, and before implementation or proof when the local environment is not known-good.
- Other skills should delegate repository placement, alignment, and setup decisions here instead of repeating layout or stack setup rules. A structure review remains read-only unless changes are authorized.
- When the user invokes this skill directly without a narrower request, prepare the project named in the chat or the current project if none is named. Inspect the repo, fill in clear setup gaps from the matching assets, verify the result, and report it. An explicit review, diagnosis, or planning request stays read-only. When another workflow invokes this skill, honor that workflow's scope.
- A direct preparation request includes a brownfield structure assessment, even when the app already starts. Compare the current layout with the applicable guide and present a concrete alignment recommendation before dependent changes. Existing paths are evidence, not by themselves a decision to retain every path.
- Preparation includes the in-scope changes needed to make the setup work, even when existing host startup passes. Honor explicit scope limits and platform choices.
- Keep setup changes minimal and reversible. Do not delete existing `.venv`, `node_modules`, `vendor`, `.env`, database files, caches, uploads, or generated assets unless the user explicitly asks.
- Never print secret values. When reporting `.env` work, mention filenames and missing keys only.
- Prefer repo-provided setup scripts, Make targets, package scripts, Docker files, and documented commands.
- If setup requires missing credentials or external services, stop with the exact blocker and continue with any checks that do not require those services.
- Discover relevant local CLIs, package managers, containers, browser/app automation, MCP tools, and repo scripts before reporting that setup cannot continue.
- Report the exact install or enablement needed for a missing capability. Independent supporting checks can continue, but cannot replace unavailable required proof.

## Discover Project Shape

Start with the requested outcome. Identify who runs the project, what they need to start or build, and the result that confirms it works. Read the conversation and relevant project docs, manifests, tests, tasks, and delivery files. Identify the existing or proposed project roots, what each maintained component owns, and which components run, build, and release together. Distinguish application source from shared infrastructure, external services, and generated artifacts. A `package.json`, Python package, or folder name alone does not establish a project boundary.

For infrastructure and release work, use [Infrastructure Delivery](../coding-infrastructure-delivery/SKILL.md) to identify existing owners and compose the missing capabilities. Check related repositories and the actual consumer before picking a starter. A Terraform directory in each environment can consume an existing platform. It does not imply creating another cluster. Complete requested layout changes independently of unresolved provisioning choices.

Use the [layout guide](assets/layouts/README.md) to choose one component, a browser app and API, a system with named components, or [multiple independent projects](assets/layouts/multiple-projects.md). Select a matching starter for each project in scope. If the stack differs, apply the guide to that stack and reuse compatible assets selectively. State the chosen roots, component paths, reference, and important assumptions. Keep this decision in the task discussion or existing project documentation.

During preparation, if the repository has no usable structure, use the known project objective and stack to create the matching starter structure. If a component is missing, add its starter when the project objective establishes that the component belongs. For example, an agreed web app with an API needs a frontend starter if the frontend is absent. An API-only project needs only its backend setup.

Proceed with authorized routine setup and reversible alignment when the goal and boundaries are clear. If the objective, stack, or project boundaries cannot be determined, use [Product Partner](../coding-product-partner/SKILL.md#discover-and-decide) to ask a focused question with a recommendation and the affected paths or consumers. For example, clarify whether a UI and API release together when that changes the repository split. If the effects of a substantial reorganization are still unresolved, discuss changes to ownership, deployment contracts, external paths, data, or an active runtime before applying them. Continue work that is independent of the decision.

## Workflow

1. Read local authority first:
   - `docs/ARCHITECTURE.md` if it exists.
   - `docs/TESTING.md`, `docs/CONVENTIONS.md`, `README*`, `Makefile`, and package/tool config when relevant.
2. Apply [Discover Project Shape](#discover-project-shape), then select the matching guide or starter before creating manifests or installing dependencies. Detect stack signals:
   - Python: component `pyproject.toml` or `requirements*.txt`, documented source packages, root manifests, `pytest.ini`, and `tox.ini`. Recognize the bundled scaffold's `backend/app` without requiring that path elsewhere.
   - Node (backend or frontend): component `package.json`, lockfiles, `vite.config.*`, `next.config.*`, and root manifests. Recognize the bundled scaffold's `frontend/app` without inferring component responsibility from its language.
   - PHP/Laravel: `composer.json`, `artisan`, `phpunit.xml`, `pest.php`, `.php-version`.
   - WordPress: `wp-config.php`, `wp-config-sample.php`, `wp-content/`, or WordPress Composer packages.
   - Other: Docker, devcontainer, Nix, direnv, mise, asdf, language lockfiles, or custom scripts.
3. Inspect tool availability relevant to the proof: PATH, repo scripts, Makefiles, package scripts, Docker files, local apps/connectors, browser automation, database clients, and cloud CLIs named by docs or proof.
4. Load only the relevant sections of [stack-reference.md](references/stack-reference.md).
5. Apply [Compare With the Matching Starter](#compare-with-the-matching-starter). State the layout and material gaps in the chat before filling them. For preparation, bring every in-scope setup path into alignment using [Idempotent Preparation](#idempotent-preparation).
6. During preparation, create or update root `.gitignore` when missing or clearly incomplete. Adapt the [Gitignore Policy](#gitignore-policy) template to the project.
7. For authorized preparation of a runnable application, create or update `.vscode/tasks.json` so the user can start the entire local app from VS Code. Preserve working repository/starter tasks and fill only missing parts. Use the bundled generator for the standard task structure and adapt its commands, component paths, dependencies, and readiness signals to the actual runtime. A read-only structure review does not create task files.
8. Apply Structure Alignment Check to the reviewed or prepared paths, then run the narrowest repository-native dependency or readiness check needed by the active work. A structure-only review need not install dependencies or start services. Do not run a full suite or gate as a routine setup prerequisite. Repository-required gates remain supporting verification under the coding lifecycle skills, separate from feature proof. Give the [project setup report](#output-shape) in the chat.

## Idempotent Preparation

- Inspect the current files and runtime state before writing. Adapt the applicable assets to the actual components, lockfiles, commands, ports, and persistence. Fill missing pieces and repair mismatched ones. Preserve project-specific settings, existing credentials and data, and unrelated work.
- Merge by stable identity, such as a VS Code task label, Compose service name, or environment key. Reuse an existing compatible definition. Add or update a rule once. Compare the desired contents with the current file before writing. Preserve existing private environment values and generate missing local defaults only once.
- After checking the resulting run paths, repeat the same preparation from the resulting state. Verify that the second pass changes no setup files, adds no duplicate definitions, and leaves existing credentials, volumes, and healthy services in place. Use a disposable equivalent when an idempotence check would disrupt an active runtime. Report any part of the second pass you could not verify.

## Compare With the Matching Starter

1. Open the selected starter's file tree and run guide. Compare both against the target repo, including hidden files and relevant run, deployment, and integration entry points. Use a scoped file inventory or disposable reference copy. Trace each expected capability to the target files that provide it, including equivalents at different paths.
2. Record material differences before changing files. For each gap, identify the starter asset, the target path, and the decision to add it, adapt an existing file, or leave it out because it is optional or conflicts with an established project choice. Resolve linked configuration together, such as a Terraform resource, provider, and backend or a VS Code task, service name, and working directory.
3. During preparation, apply the missing and mismatched pieces that belong to the agreed project. Rerun the comparison after editing and check the affected entry points. For a read-only review, report the same findings and proposed changes. Report “no changes needed” only after the comparison accounts for the matching starter's relevant capabilities. Passing startup or Terraform validation verifies the files that exist. It does not check for missing capabilities.

For an existing repository, compare placement as well as capability. Identify component roots and deployment assemblies, including root-level Compose files, environment examples, proxy configuration, and their callers. If deployment files are outside `deployments/`, recommend concrete source and destination paths or explain the evidence for retaining the established arrangement. Identify affected commands, CI, mounts, build contexts, environment loading, data, and external consumers before moving anything. Present the recommendation and tradeoffs in the chat before dependent work; ask only when the effects or an applicable authority boundary remain unresolved. Do not create an empty `deployments/` directory to satisfy the comparison.

For a repository-wide alignment request, inventory every root entry, including hidden files and local ignored state, and the immediate contents of each deployment environment. Classify each by actual ownership and use: component source or tooling, shared integration or proof, deployment, documentation, tool-required entrypoint, or local state. Propose a destination for each movable item and a concrete reason for each retained item; do not treat a shared workspace manifest, Docker ignore file, or CI entrypoint as immovable without checking its consumers and supported alternatives. Distinguish shared assets from component-specific assets by their real callers. Preserve ignored state, private values and active runtimes; never relocate or delete them merely for cosmetic alignment.

Agree or infer the complete target tree before carrying out repository-wide moves. When the user requests structure first, complete and check the agreed path changes and their callers before changing deployment internals. Do not report the whole repository aligned after checking only selected paths: compare the resulting root and every in-scope environment against the target, explain remaining exceptions and blockers, and verify changed entrypoints. A compatibility link is an interim exception when it leaves an unwanted old path; identify when and how it can be removed.

Name deployment directories for actual environments: normally `local`, `dev`, `staging`, and `prod` as applicable. A filename such as `server` identifies a runtime, not an environment; trace its callers and destination before mapping it. If the target environment is ambiguous, present the evidence and ask instead of inventing `deployments/server/`. Keep feature-specific proof fixtures with their owning proof, unless they are genuinely shared deployment infrastructure; `proof` is not an environment by default.

For a full-stack environment review or preparation, assess three target environments: local uses Docker Compose; dev and prod each use Terraform and Kubernetes. For dev and prod, compare both `deployments/<environment>/tf/` and `deployments/<environment>/k8s/` with the [reference assets](assets/environment-infrastructure/README.md). Report each missing or unverified component separately, even if an existing server uses Compose. Existing Compose is evidence of the current runtime, not a reason to waive the dev and prod targets. An explicit project-specific platform override takes precedence.

For this default, organize `deployments/` by environment: `local/`, `dev/`, `prod/`, plus additional real environments when applicable. Dev and prod contain `tf/` and `k8s/`; keep local Compose, local helpers and its configuration under `local/`. Place component-owned gateway files with their component, feature-only fixtures with their proof, and CI entrypoints with the delivery configuration. Where shared deployment assets or an existing server cannot fit without duplication or breaking a caller, describe the exception and migration path; do not silently label the tree aligned. Explicit project choices override this default.

A full-stack review or preparation also targets Azure Pipelines for delivery. Compare the repository's build, artifact publishing, and dev/prod release paths with the [pipeline patterns](../coding-infrastructure-delivery/references/pipelines.md) and their Azure DevOps assets. Report missing or unverified Azure Pipelines even when another CI system exists. Preserve existing CI until a migration is authorized. An explicit project-specific CI override takes precedence.

The stated full-stack target is already the default: do not ask the user to choose it again merely because a different runtime or CI exists. Trace an unresolved server environment or application behavior separately and continue independent authorized work. If the user directs a CI migration, distinguish creating its files from registering, configuring and verifying the replacement. Do not imply the old delivery path remains functional after removing its required entrypoint; surface the exact cutover prerequisite and preserve it until the user authorizes interruption or the replacement is ready.

A read-only review recommends the missing target structure and identifies migration decisions; it does not create files. Authorized preparation adapts the target configuration to the actual workloads. Select the cloud provider before writing provider-specific Terraform; report that part as pending if it is unknown. Preserve the existing runtime, state, and data. A target layout does not authorize provisioning, deployment, or migration. Do not assign an ambiguous existing `server` deployment to dev or prod without evidence.

## Selection Rules

- If multiple stacks exist, prepare only the stacks touched by the requested work or checks.
- If package managers conflict, use the lockfile or repo documentation. Do not mix `npm`, `yarn`, `pnpm`, and `bun` in one project without clear repo precedent.
- If no setup command is documented, use the ecosystem default from the stack reference.
- If local toolchains are incomplete, prefer documented containers or devcontainers over installing unrelated global tools.
- Do not add dependencies for setup convenience unless the task explicitly includes dependency work.
- For n8n, default new custom workflow code to Python. Keep native nodes and expressions where appropriate, respect explicit language choices and established code, and do not convert existing workflows solely to apply this default. When Python execution is needed, prepare and verify the selected n8n runtime's Python support as part of authorized setup; if unavailable, report the concrete limitation rather than silently switching languages.

## Repository Files

- Do not generate `Makefile` or `PRODUCT.md` by default. Preserve existing files unless the user requests removal; an explicit artifact request can override these defaults.
- `README.md` is optional. Keep useful existing documentation. The bundled copier places its guide at `docs/README.md` and does not create a root README.
- Use direct tool commands, established package scripts, or VS Code tasks for local work. Do not introduce Make as a dependency or replace it with a new umbrella task runner solely to enforce a convention.
- Read product context from existing repository material and native task history. Do not create a mandatory replacement document under another name. Apply these defaults when a specialist such as Impeccable asks for `PRODUCT.md`; its absence does not block the user's work.

## Full-Stack Delivery Default

For a new full-stack web app or a request to prepare an existing full-stack web repository, use Docker Compose locally, Terraform plus Kubernetes for dev and prod, and Azure Pipelines for delivery. An explicit project-specific platform override takes precedence. Preserve established deployment and CI paths until any migration is authorized.

- Provide Dockerfiles for the app components, a Compose entry point for the complete local stack, and a documented setup, start, and stop path. Use the same Compose entry point in VS Code. Keep optional host workflows available when useful.
- Provide production images and a runnable configuration for those images. Prepare separate dev and prod Terraform roots and Kubernetes manifests for the actual workloads. Select the cloud provider before configuring provider-specific resources; if unknown, report those resources as pending instead of guessing. Include environment examples, readiness, persistent data configuration when needed, and instructions for secrets and public ingress. Prepare the package locally. Publishing, provisioning, and deployment require separate authorization.
- Adapt the [Azure DevOps pipeline assets](../coding-infrastructure-delivery/references/pipelines.md) to the actual component builds, image registry, and dev/prod release path. Choose container or static-hosting patterns from the real application runtime; a server-rendered frontend cannot be assumed to fit a static-hosting asset. Keep new pipelines manual and unregistered until the target, connections, secrets, and release gates are decided. Some reference assets publish or deploy even on a manual run: do not run them without authorization. Report separately whether build, publish, and Kubernetes rollout are configured and verified.
- Build and start the local stack from a fresh checkout. Verify the app through its normal entry point and read saved data after restart when the app persists data. Build and smoke-test the production package with disposable local settings. Report any remaining runtime verification separately from what was packaged.

### Preparing An Existing Full-Stack Repository

Inspect the local Compose stack and, separately for dev and prod, the Terraform root, Kubernetes manifests, images, and release path. Inspect Azure Pipelines as well. Report missing and unverified pieces even when an existing Compose server or another CI system works. Add or repair in-scope configuration during preparation. Reuse the app's existing entry points and supported persistence model. Keep existing host, server, and CI paths working until their replacement is authorized.

Raise unresolved choices that would change application behavior, migrate existing data, or cross an authority boundary. Continue independent setup while the affected work waits. Build and smoke-test the production package locally. Publishing, provisioning, and deploying require separate authorization.

## Starter Selection

Use the [repository starter guide](references/scaffold.md#select-a-layout) to choose a template folder and copy it into a new project. Honor explicit stack and platform choices.

- Greenfield: copy the selected starter into a new directory. If the destination already contains Git metadata or documentation, copy to a temporary directory and integrate the required files without overwriting existing work. For an unmatched stack or topology, map actual component paths and run commands to the closest guide before writing files.
- Brownfield: inventory the current project structure as the starting point, not automatic acceptance of every placement. Compare component ownership, paths, and run and deployment commands against the applicable guide. Recommend meaningful alignment or explain why the current arrangement should remain. Reuse matching files and fill gaps within the requested preparation scope. Apply compatible changes in place, updating all callers when an authorized path moves. Generate a temporary reference copy when useful. Keep narrower repairs and reviews within their scope.
- Integrate starter files selectively into existing projects. Preserve application behavior, data, secrets, and unrelated work. Migration beyond setup belongs to the coding lifecycle and domain skills.
- Use the selected starter's direct commands, locked dependencies, and VS Code tasks. The bundled FastAPI entry point is `app.main:app` from `backend/`. For full-stack environment files, use the commands in the generated guide.
- This skill owns starter selection and environment readiness. Domain skills own application implementation; the active coding lifecycle owns product acceptance and proof. The included notes demo does not define the requested product.

## Greenfield Layout

This skill is the single owner of repository placement and alignment across stacks. Organize maintained applications by component responsibility; domain skills own each component's internal architecture and framework structure. Use `backend/` and `frontend/` when they represent the actual applications. Prefer named components when those categories would group unrelated services or split one full-stack application. Source ownership and runtime location may differ: an integration can own a PHP gateway that executes inside the supplied website.

Use the [layout examples](assets/layouts/README.md) to choose a proportionate structure: [single service](assets/layouts/single-service.md), [web and API](assets/layouts/web-api.md), or [mixed components](assets/layouts/mixed-components.md). Each links to its runnable asset and generation command. Choose only the components that the actual project needs. The default React/FastAPI starter keeps its `backend/` and `frontend/app/` paths.

- Keep the root focused on actual components, shared documentation and deployment configuration, required tool files, and local ignored state. Create `.vscode/` for authorized runnable setup and the root `.venv/` only when Python setup needs it. Do not add umbrella folders merely to classify components by language or frontend/backend technology.
- Keep package manifests, lockfiles, dependency files, tool configuration, Dockerfiles, application tests, installers, workflow definitions/generators, and reusable component utilities with their component. Run installs and package scripts there. Never copy a Python environment into source control.
- Keep shared architecture, development, and operational documentation under `docs/`; existing capability-local documentation can remain with its subject.
- Group environment configuration, private env files and examples, Compose assemblies, and deployment setup under `deployments/<environment>/`. Keep component-owned installers and diagnostics with their component even when deployment invokes them. For the full-stack default use the environment layout in [Compare With the Matching Starter](#compare-with-the-matching-starter); account for shared or legacy files as explicit exceptions. Put Terraform in `deployments/<environment>/tf/` and Kubernetes manifests in `deployments/<environment>/k8s/`.
- For full-stack preparation, include Azure Pipelines entrypoints appropriate to the component and release boundaries unless the user explicitly selects another CI platform for that project. Adapt the supplied Azure DevOps assets; do not activate or run publishing or deployment. Keep existing CI entrypoints during migration and propose exact changes before removing or moving them.
- Create the components and environment configuration required by the task. For full-stack preparation, local, dev and prod follow the delivery default above; do not create empty folders or pretend placeholder resources are deployable. Other projects do not acquire a frontend or cloud resources solely to fill the tree. Environment-only setup does not authorize implementing application behavior.
- An explicitly selected `app/` layout groups named components under `app/<component>/`; keep each component’s source, configuration, tests, and build files together. Place assemblies in `deployments/` and shared documentation in `docs/`. Update path consumers and preserve local runtime state when relocating an existing project.
- Explicit layout and platform choices take precedence. Move files when needed for the requested alignment and update their path consumers together. Confirm a move separately when it would disrupt an existing runtime, require a data migration, or change a path used outside the project.
- Before reporting readiness, verify the selected component paths and documented command working directories as well as dependencies. For a changed `.gitignore`, use `git check-ignore` to verify representative nested source/config files are visible and dependencies, secrets, and generated artifacts remain ignored. A successful dependency check or generic gate alone does not establish those outcomes.

## Structure Alignment Check

Compare the observed layout with the applicable guide and any explicit project-specific decisions. An existing deployment shows the current runtime; it does not waive the full-stack target unless the user explicitly selects an alternative for that project.

For a full-stack review or preparation, run `python3 "${CODEX_HOME:-$HOME/.codex}/skills/coding-prepare-environment/scripts/check_structure.py" <repo-root>`. The read-only check reports missing or unexpected deployment paths and root entries needing ownership review; use its options for established additional environments or accepted root entries. For a confirmed shared tooling directory such as `deployments/migration`, pass `--tooling migration`. It cannot exempt an environment. Treat its nonzero exit as findings to assess, not authority to move files. A clean result verifies directory shape only, not ownership, correct configuration, deployment readiness or runtime. Report unresolved findings and justified exceptions.

- For every full-stack app, check host startup if present and the local Docker Compose stack. Check dev Terraform, dev Kubernetes, prod Terraform, and prod Kubernetes separately, even when the repository has no deployment directory or uses a Compose server. Report each as verified, present but untested, or missing. For an explicit project-specific override, identify the override and check its equivalent paths.
- Check Azure Pipelines build, artifact publication, and dev/prod release configuration separately. Report missing or unverified paths even when another CI platform is present. A container-publishing job is not evidence of Kubernetes rollout. Do not claim a live pipeline is verified from local YAML validation.
- If only host startup passes, report host startup as verified and name the missing or unverified deployment paths in the same handoff. For a preparation request with missing packaging, follow [Preparing An Existing Full-Stack Repository](#preparing-an-existing-full-stack-repository). The alignment check also applies to read-only reviews.
- Check each in-scope project against its own guide, starter, or established layout. Verify the shared assembly or integration entry point when the request changes work across project boundaries. Distinguish maintained source from generated artifacts and unused legacy folders.
- Trace dependency installs, application entrypoints, tests, VS Code task working directories, Docker build contexts and COPY paths, Compose mounts, CI scripts, and documented commands to the files they use. Verify that paths resolve from each consumer's working directory.
- Check that each requested environment selects its own deployment files and Terraform state. Preserve existing state keys, resource addresses, and release ownership; a directory preference does not authorize a state or application migration.
- Check Git visibility for nested source, manifests, pipeline scripts, and deployment configuration, and exclusion of dependencies, secrets, state, and generated output.
- Report the selected layout, observed mismatches, justified exceptions, checks run, and remaining gaps. Propose concrete source/destination paths before any unapproved relocation. Generic gates support these checks but do not establish layout alignment by themselves.

## Terraform Deployment Structure

When authorized work includes Terraform scaffolding or deployment layout, read [Terraform conventions](references/terraform.md). Use its environment roots, file responsibilities, naming locals, and HCL formatting. For Azure, use the [generic Azure root template](../coding-infrastructure-delivery/assets/terraform/azure-root) or the [standalone AKS template](references/terraform.md#standalone-azure-aks-repository), according to scope. For DigitalOcean, read [DigitalOcean adaptations](references/terraform-digitalocean.md) and use the [DigitalOcean root template](../coding-infrastructure-delivery/assets/terraform/digitalocean-root). Other providers can reuse the organization with their own resource and state configuration.

For a complete AKS starter copy, include `prod-infrastructure-aks/tf/`, `prod-infrastructure-containerregistry/`, and the standalone `prod-terraformstate/` folder. Check the distinct backend keys. When adapting an existing project, include the registry root only if the project needs a separate registry. Preserve existing state bootstrap and backend configuration.

Define Terraform configuration with `locals`, including `local.input` and separate maps for related settings. Do not introduce Terraform input variables, `var.*` references, `variables.tf`, tfvars, or `TF_VAR_*` configuration workflows. Provider authentication still uses the operator's credential environment; keep secrets out of locals. Backend blocks retain literal settings because Terraform does not allow locals there.

Terraform assets are separate from the React/FastAPI copier and are not added to every application. Create only requested components and environments. Preserve existing roots, state keys, and resource addresses; adding this convention does not authorize a migration, cloud provisioning, or deployment.

## Gitignore Policy

Root `.gitignore` setup belongs to this skill because it is cross-stack repo hygiene.

- Preserve project-specific rules in an existing `.gitignore`; when creating or updating it for setup, align it with the four-section policy below. Leave unrelated ignore files alone.
- Copy [assets/gitignore.template](assets/gitignore.template) to the new root `.gitignore`. For an existing file, preserve project-specific rules. Keep section 1 (`*`) and section 2 (`!*/`) unchanged unless technically unavoidable; explain any necessary exception.
- Section 3 allows required source/config/docs file types or specific filenames. Do not allow entire trees with `!directory/**`.
- Section 4 blocks generated, local, secret, and runtime artifacts, including allowed file types inside those directories.
- Stack/domain skills may require extra paths, but this skill owns the root `.gitignore` update.
- Never whitelist `.env`, secret-bearing local config, dependency directories, build outputs, caches, uploaded media, or database files.
- Do not replace a whitelist `.gitignore` with a blacklist-style file.

Tailor sections 3 and 4 to the project before use: add its required source files, manifests, and configuration, then block its generated and sensitive files. Allow `.env` examples only when they contain no credentials; keep real environment files ignored. Verify nested source/config visibility and artifact exclusion with `git check-ignore --no-index`; for an uninitialized project, use a temporary Git repository.

## VS Code Run Tasks

Authorized preparation of a runnable application must leave a usable root `.vscode/tasks.json`. Inspect the existing file first. Preserve working starter/repository tasks, environment settings, inputs, platform overrides, and prerequisite chains; add or repair only what the local run journey needs. Reuse reference project portal's structure, not its product commands, old paths, or tunnel URL:

- `frontend`: the selected frontend dev command in its package directory.
- `backend:app`: the selected backend process or development Compose service in its actual working directory.
- `backend`: aggregate the backend and any explicitly required supporting processes.
- `fullstack`: start all required app components in parallel, with dedicated terminals. A single-component application includes only that component.
- Add finite setup, database readiness, or migration tasks before servers when the app requires them. The bundled starter's `fullstack` task starts the Compose stack and `containers:down` stops it. Preserve the `setup`, `db`, `migrate`, and `dev:ready` graph for its optional host workflow.
- Include a stop task for a Compose-managed runtime, such as `backend:down` or the starter's `containers:down`, preserving data volumes. Stop host dev servers with VS Code's Tasks: Terminate Task command.
- Include ngrok only when the accepted local workflow needs a tunnel and that command is selected. Ordinary local startup does not require ngrok.

Preview missing standard tasks, then repeat without `--dry-run` to apply:

```bash
"${CODEX_HOME:-$HOME/.codex}/skills/coding-prepare-environment/scripts/generate_tasks.py" <repo-root> --dry-run
```

The generator selects components present at `backend` and `frontend/app`, detects Node package-manager and dev/start scripts, and uses the root `.venv` for Python. Override paths for established layouts. It detects `main:app` or `app.main:app` for FastAPI; other backends can provide an explicit command. Use `--components backend|frontend|fullstack` when directory detection cannot describe the accepted runtime.

The generator keeps existing standard labels and reuses an equivalent command under its existing label when those settings match. To keep a complete established startup workflow, pass `--use-existing LABEL`. If Python entry-point detection fails, select the existing workflow or pass `--backend-app-command`. Additions preserve existing JSONC comments and task definitions. Use `--replace` only for intentional replacements of standard labels.

For a reference project-style container backend, adapt these arguments to the inspected project:

```bash
"${CODEX_HOME:-$HOME/.codex}/skills/coding-prepare-environment/scripts/generate_tasks.py" <repo-root> \
  --backend-cwd '${workspaceFolder}/deployments/dev' \
  --backend-app-command 'docker compose up --build backend' \
  --backend-down-command 'docker compose down'
```

Keep the real service name, Compose/env-file paths, package manager, ports, and authentication flow from the repository. Use `--frontend-command`, `--frontend-cwd`, and `--backend-cwd` for other established entrypoints. Add existing prerequisite labels with repeated `--backend-depends-on` or `--frontend-depends-on`. Use `--backend-ngrok-command` only for an explicitly selected tunnel workflow; generating its task does not start it.

By default the generator preserves existing labels and adds missing ones. `--replace` replaces only selected standard labels after their commands and dependencies have been reviewed; never use it indiscriminately over starter tasks. Existing JSONC comments are not retained when the generator writes formatted JSON. Invalid input must remain untouched.

Run long-lived dev servers as background tasks with dedicated terminals. The generator and starter track Uvicorn and Vite startup output with background problem matchers. Supply `--backend-ready-pattern` or `--frontend-ready-pattern` for a known custom readiness line, especially when a background task is a sequential dependency or debug prerequisite. An unknown command does not acquire a guessed readiness signal. See [VS Code's task guidance](https://code.visualstudio.com/docs/debugtest/tasks) for background dependency behavior.

For a Compose-managed stack with a two-task workflow, expose `fullstack:up` and `fullstack:down`. Use `hide: true` for the startup and log tasks. Use the repository's Compose entrypoint for startup, logs, and shutdown so they select the same project and configuration. Verify startup from a fresh checkout without private overrides when the repository treats them as optional.

- Run the detached Compose startup and one dedicated log task per long-lived service in parallel so the terminals open immediately. Keep readiness in the startup task. Each log task should show a waiting message and attach as soon as its container is running. Compose can return successfully with no logs when the container does not yet exist, so use a bounded wait that points to the startup task on timeout.
- Stop the same services and preserve data volumes. Set `presentation.close: true` for task terminals that should close on exit. Run a fresh start and stop through VS Code when UI access is available. Confirm that the log processes exit and their tabs disappear, and check that pre-existing interactive terminals are still present. Shell checks can verify the log processes but leave the tab behavior unverified.

Before reporting setup complete, resolve the start task through its dependency labels, confirm each command/cwd and prerequisite order, start the required local services when authorized verification needs them, and check the app through its actual frontend/API entrypoint. Report the task label, local URL, stop action, and any unavailable startup checks. File existence alone does not prove the entire app can run.

## Output Shape

Summarize the project goal, detected stacks, selected layout, and any assumption that affected setup. Report the important gaps found and the changes applied, with links to the affected files. Cover applicable repo structure, startup, Docker Compose, production packaging, and VS Code tasks. Include `.gitignore` status when checked.

State which paths were verified, the commands or task labels to run them, and any remaining gaps or decisions. For a read-only review, list the proposed fixes in the report. Save a separate report file only if requested.
