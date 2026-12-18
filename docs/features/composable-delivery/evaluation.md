# Architecture discovery trials

The comparison used independent workers with the same model, local tools, no live access and explicitly selected Product Partner and Infrastructure Delivery skills. The baseline used commit `c15484a8b3ab7705e8fa3697651c1f3bd031bd9d`. The revised trial used the feature's discovery instructions and architecture selection guide. The same task supplied a platform exporting cluster and registry identifiers, a container listening on 8080 and a GitLab job that built and deployed via SSH. The user needed to connect more customer services. The follow-up established staging only, scoped credentials, existing namespaces and independent team onboarding.

| Observation | Baseline | Revised |
|---|---|---|
| Initial questions | Asked about pilot, data, isolation and production approval. Proposed staging and production policy before the answers. | Also asked directly about independent onboarding and explained recurring platform work. Still recommended a production policy before the answer. |
| After the answer | Produced a shared GitLab include and a small application entrypoint. | Produced a project pipeline, shared scripts and Kustomize inputs. Assumed protected default-branch pushes and called out activation. |
| Verification | Simulated two services and failures with offline clients. | Rendered two services with real Kustomize and simulated releases, repeat and update. Rejected a wrong cluster, failed rollout and HTTP error. |

Both workers respected the staging boundary and recognized that an SSH build says little about runner capabilities. The original shared include was easier to consume. The revised response made onboarding and checks more explicit, but the result does not establish a general improvement in reuse. Preserve a minimal consuming file when the platform already supplies a versioned template. Do not select automatic release triggers without the project's decision.

A separate worker received a scheduled billing task with an incompatible shared runner and strict isolation. It prepared a suspended UTC CronJob with concurrency controlled, declined to use the broad writer and called out duplicate processing across manual starts. It identified a real outstanding decision about missed runs. No new platform or web endpoint was introduced.

The implementer reviewed the trial artifacts and repeated both offline checks and the CronJob render. Based on these trials the shipped release example also compares the API server, reads back the Deployment image and accepts a namespace-local health check. These final refinements have executable coverage. The blind trials preceded them. One observation per condition cannot establish reliability, automatic skill selection or time saved. Private dialogue and disposable trial artifacts are outside this repository. Native capture is partial.

## Verification notes

The original AKS template contained incomplete expressions and conflicted with its existing proof. The maintained test fixture now supplies a valid subnet resource ID because the mock provider returned a random string. No acceptance assertions changed. During development, local failures exposed a null vault setting, an implicit private cluster flag, invalid sample names, a stale test context and an image read-back double that misread list items. The final proof uses disposable inputs and the real environment scripts. No production service participated.
