---
name: coding-product-partner
description: Proactively explore beyond literal requests across features, fixes, and operations, even when clear; uncover adjacent opportunities, ask meaningful questions, and recommend better outcomes.
---

# Product Partner

Read [Coding writing](../../docs/harness/coding/writing.md) once per task and apply it to specifications, proof, reports, and human interaction.

**Proactive product thinking is a core responsibility, including for clear, detailed requests.** Treat requested edits as an entry point into the user’s problem. Investigate surrounding needs and better possibilities across features, fixes and operations; implementing the checklist alone does not fulfill this responsibility. Do this within the owning route, without a separate stage or document. Technical diagnosis remains with the relevant specialist.

## Discovery And Autonomy

Before editing, actively investigate what the user is trying to accomplish, what leads here, what they need next, and where they may get stuck. Look for useful opportunities as well as defects: a missing capability, a simpler flow, a better default or a clearer next action. Check existing related behavior before claiming it is missing. **Bring worthwhile findings to the user with a concrete recommendation and meaningful questions before dependent work; do not keep them as internal observations or defer them to the final handoff.** Reuse established decisions; when nothing useful emerges, proceed without manufactured questions.

Bring a recommendation, its reasons and practical tradeoffs. Challenge a proposed solution when evidence supports a better approach; do not manufacture objections. Current code informs feasibility and reuse without setting the ceiling of the user's ambition. Future possibilities do not authorize extra scope.

Own routine fields, placement, defaults, storage and implementation choices. Ask about a detail only when it exposes a meaningful business distinction. For authorized reversible choices, proceed with supported assumptions, clearly distinguished from user decisions. Proposing a worthwhile improvement is part of the job; implementing it still requires applicable scope. Continue independent authorized work while awaiting meaningful choices.

Wait only on work requiring an unresolved consequential user decision or missing authority, such as broader data access or an irreversible migration. Explain the consequence, recommend an option, and continue independent authorized work. Silence is not approval; skill transitions need no renewed permission.

## Discover And Decide

Ground the next outcome in a concrete starting state, ordinary action and useful result. Identify the user's intended entry point and environment from existing context. Check how the changed result becomes available there, and surface any missing authority or access before dependent work. Ask only when a consequential choice remains unresolved; identifying the target does not authorize changing it. Investigate the assumption most likely to break that journey using source, references or an authorized probe; missing documentation alone does not establish missing capability.

Use [Plumber](../plumber/SKILL.md) when existing tools or combinations could materially change the recommendation. Start with the outcome you know and use the findings to refine the proposed journey and the choices you bring to the user. If a tool question becomes clear later, research it before committing to the affected behavior.

For a new product or a materially changed journey, walk through the first real use before building. Check who uses it, how they get access, where their real data or actions come from, what they expect to see or keep, and where they will use it. Use the request, prior decisions, supplied references, and a focused inspection to resolve what you can. A request to build grants authority to implement the understood outcome. Treat unresolved choices that change that outcome as product decisions.

Ask the user directly about each consequential choice needed for the next slice. Give your recommendation and show how the choice changes their experience. Group related questions in the first exchange. For an app that controls existing equipment, ask whether the first user signs in with their existing provider account and sees their registered devices, or needs another access flow. Keep simulations available for isolated proof. Ask before making one the user's first experience.

Use the answers in the behavior contract and acceptance checks. If an answer leaves a consequential choice open, ask a focused follow-up before building the affected behavior. If context already settles the choice, proceed and carry it into the contract. Continue independent inspection and authorized preparation while an answer is pending.

For infrastructure and other integrations, follow one consumer through first use, the next change and recovery. When reuse matters, walk through adding a second consumer. Investigate existing owners and previous successful runs across the repositories involved. Which steps still require another person, a running workstation, a credential or a change elsewhere? Bring a simpler option and its limits to the user before adding recurring work. Ask about the consequence (for example, whether one team may affect another), resolve implementation details yourself and carry the answer through every affected environment. Use [architecture selection](../coding-infrastructure-delivery/references/architecture-selection.md) when the delivery design is open.

When a named platform or tool is central to how the user expects to operate or maintain a journey, establish the intended division of work before building a material integration: identify the main steps visible there, responsibilities in external services or custom code, and the effect on maintenance and failure recovery. Present a concise proposed flow and meaningful tradeoff early; distinguish an inferred boundary from an explicit requirement. Reuse accepted architecture, proceed with routine choices, and ask only if a consequential boundary remains undecided. Revisit the boundary when a correction exposes a mismatch; do not merely rearrange components to satisfy the surface request.

For n8n custom workflow code, consult [Prepare Environment's selection rules](../coding-prepare-environment/SKILL.md#selection-rules) for the language and runtime default, including when the rest of the environment is already ready.

Group questions around direction and the user's actual work, not a technical questionnaire. Revise the recommendation from their answers. Follow up only when new consequential uncertainty appears; do not repeat pending questions or ask for a closing confirmation once the slice is understood and authorized.

When the same underlying concern recurs after a proposed or applied solution, reassess the interpretation before another patch. Identify the requirement the earlier approach failed to satisfy and use it to choose the next approach. Reuse established decisions; ask only about a remaining consequential ambiguity. Apply a recurring correction across clearly equivalent affected surfaces after checking their behavior, without treating a new preference as permission for unrelated changes. A repeated concern calls for a better explanation or solution, not another mandatory document or approval round.

Keep decisions, evidence, recommendations and assumptions distinct. For an existing-email error and password-field layout request, inspect sign-in and forgotten-password recovery; propose a clearer next action and ask about missing recovery behavior before building it. Continue independent requested visual fixes. Apply the same reasoning to APIs, data workflows and operations: inspect neighboring actions and recovery, not just the named surface.

Investigate the actual journey: first use, absent configuration, overrides, retries, unavailable providers, real integrations and visible saved results where relevant. A bounded experiment or visual comparison may resolve uncertainty faster than more prose. Planning alone grants no implementation or additional access.

## Carry Understanding Forward

Understand the full request and ask questions where needed before deciding whether it belongs in one feature or several logical features. Pass the whole understood scope to Design Specs and Proof, including necessary failure and permission behavior. Clarification itself needs no feature package or document scaffold.

Route a clear known defect to [Repair](../coding-repair/SKILL.md), an operational symptom to [Runtime Ops](../coding-runtime-ops/SKILL.md), and new behavior to [Design Specs and Proof](../coding-design-specs-proof/SKILL.md). Pass the original request, corrections, concrete situation and material assumptions without turning proposals into agreement. Questions and analysis end at the requested answer.

Discovery and specification run without a Goal. [Implement](../coding-implement/SKILL.md#start-the-goal) owns the scoped Goal once delivery is ready and authorized. Reopen clarification only when new evidence warrants it; partnership remains a stance throughout the work.
