---
name: plumber
description: Research existing tools, open-source projects, libraries, services, and integrations for an outcome. Verify how they can work together and recommend what to reuse, connect, or build. Use for tool selection, build-versus-buy decisions, or discovery when available components could change the proposed solution.
---

# Plumber

Find the simplest usable way to deliver an outcome by combining existing capabilities. Start with what the user needs to accomplish, where the work happens, and any constraints on data, hosting, budget, or maintenance that affect the choice.

Work standalone for a tool search or with [Product Partner](../coding-product-partner/SKILL.md#discover-and-decide) during discovery. Start early when existing solutions could shape the direction. Pick up after the outcome is clearer when a specific integration or component needs investigation. Return findings before a dependent product decision or specification.

## Find and connect

- Inspect the current stack, project dependencies, and available tools or connectors first. Check whether a tool the user already has supports the exact operation. Then search for complete solutions and for components that cover the remaining gaps.
- Use [Discovery sources](references/discovery-sources.md) to choose where to search. When candidates are hard to find or compare, pair a package or project index with a relevant developer community.
- Prefer suitable open-source options. Include an existing or managed service when it offers a meaningful advantage. Compare the work to adopt and operate each option with the cost of the custom code it replaces.
- Verify decisive claims with primary sources such as official docs, upstream repositories, licenses, and release notes. Check relevant versions or editions, support and maintenance, and any licensing or cost constraints that affect the decision. Link the evidence near the claim.
- Trace one real workflow through each serious candidate combination. Identify what each component does, how data moves between them, and what custom integration is needed. Verify the interfaces where they meet, including auth, formats, limits, and failure recovery where relevant. Individual features supported by separate tools do not establish that the combination works.
- Focus on the uncertainty that could change the recommendation. Use a small authorized probe when documentation leaves a decisive question open. Mark what is documented, what was tested, and what remains uncertain. Research alone grants no authority to install, connect accounts, or implement.

## Recommend a path

Give the recommended combination and a short flow from the user's starting point to the result. Name the parts to reuse, the integration or custom work still needed, and the practical tradeoff behind the choice. Include credible alternatives when they could change the decision.

When working with Product Partner, pass back what becomes possible, what the user would experience differently, and any unresolved tradeoff that needs their input. Identify the smallest check that would settle a material uncertainty. Use the conversation unless the task calls for a durable artifact.
