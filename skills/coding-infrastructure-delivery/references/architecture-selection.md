# Choose an architecture from the operating model

A request to connect a build to a cluster may mean moving one release, letting each team add services independently, or introducing isolation for different customers. Start by tracing the work the person wants to stop doing. Use this guide to investigate, without introducing a questionnaire or requiring a design document.

## Find the boundary

Inspect the existing application, infrastructure outputs, pipeline entrypoints and recent successful runs where available. Follow a change from the developer through build location, authentication, destination and public or internal read-back. Distinguish the machines that schedule, execute, build and serve. Check which steps depend on a workstation or another operator. Locate the state owner, existing grants, ingress, data and recovery path. Investigate the assumption most likely to invalidate the design first.

For reusable systems, mentally add a second application with a different name, team or branch. Compare onboarding and routine releases. If a team still needs a platform edit, account registration or manual secret handoff, say so. Any new service, scheduled sync or identity needs a concrete benefit and an owner. Check whether a native feature or an existing component removes that step. Use [Plumber](../../plumber/SKILL.md) when choosing tools would change the design and [Architecture Deep Dive](../../coding-architecture-deep-dive/SKILL.md) for a material comparison.

## Bring the decision to the user

Give a short recommended flow, its material cost or limitation and the credible alternative. Identify assumptions. Ask together about unresolved consequences such as who may release, whether one team's job may affect another, whether data may move and whether interruption is acceptable. A platform name does not settle those decisions. Derive fields, runner capability and configuration location from evidence. Continue independent work.

For example, a team wants deployments without tickets. The existing runner shares credentials. Recommend using the team's already scoped identity if available. Explain which steps remain on the second service. If credentials are shared, ask whether another team's pipeline may affect this workload before proposing that boundary. Where isolation is required, consider scoped federation, dedicated runners or separate clusters according to the actual threats. A namespace alone cannot isolate jobs sharing a privileged identity.

## Compose and challenge

- For each capability choose to consume, extend, provision or omit it. Check the owner and lifecycle for each environment. Use data lookups or published nonsecret outputs for shared resources. Keep one writer for each state address, DNS record, grant and volume.
- Compare the smallest native path and a stronger alternative against the same constraints. A complex implementation can be justified when it makes routine work safer or simpler. Avoid removing protection just to shorten YAML.
- When corrected, identify the principle behind the example. Follow it through equivalent resources, consumers, tests and instructions. Reconsider the approach if the same objection recurs. Keep unrelated projects and deliberate exceptions intact.
- Trace a first release, a second change and a failure. Verify what stops, what remains available, how to recover and what the operator can observe. Name separate permission boundaries for migration, activation and retirement.
