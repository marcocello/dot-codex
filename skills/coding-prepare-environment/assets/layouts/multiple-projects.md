# Multiple projects

Use this pattern when applications have independent development or release lifecycles. Find the existing project roots from their documentation, manifests, tests, and delivery commands. A shared checkout can contain independent projects. Record which boundary owns each build, deployment, and required connection before changing paths.

## Greenfield

Choose a starter or structure guide for each project. For example, an independently released API and web client can use the [standalone FastAPI and React/Vite trees](single-service.md) in separate directories:

Copy the FastAPI folder into `orders-api/` and the React/Vite folder into `customer-web/` using the [starter guide](../../references/scaffold.md#select-a-layout).

Open `docs/README.md` in each copy. These examples run independently. Specify the actual API URL, client configuration, and access requirements when the requested project connects them. If several components form one delivered system, use the [web/API](web-api.md) or [mixed-component](mixed-components.md) guide for the shared assembly.

## Brownfield

Keep established roots, component paths, and release boundaries unless the request requires changing them. Apply the relevant starter files selectively to the project in scope. Use its lockfiles, commands, working directories, configuration, and existing tests. Check each affected project's setup and run path. Exercise an integration through its real entry point when the request changes that integration.

If the choice between one repository and separate repositories is unresolved and would change ownership or release behavior, discuss the tradeoff before moving files. Continue setup work that is independent of that decision.
