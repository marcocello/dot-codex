---
name: harness-review-interactions
description: Review the Codex harness using one or more interaction paths, related code changes, and task evidence; identify supported strengths and worthwhile improvements, including when no change is justified.
---

# Harness Review Interactions

Assess whether the harness helps or hinders actual work. Review only: report findings and recommendations without changing instructions, skills, project code, acceptance, or status. A request to review does not authorize capturing new conversations or implementing suggestions.

## Select evidence

Accept one or more paths to interaction records, directories containing them, or repositories containing `docs/interactions/`. Resolve relative paths from the active workspace; inspect each supplied path and retain its provenance. If no paths are supplied, use an unambiguous interaction location already established in the request or active workspace; otherwise ask for one or more paths. Report missing or unreadable paths and continue with any accessible sources.

Resolve the associated repository, tasks, time period, or harness component from the request and available context. Inspect related code and evidence in their owning repositories when identifiable; do not assume every interaction path belongs to the active repository. If no narrower scope is given, start with recent relevant work across the supplied sources and expand only enough to test a pattern or competing explanation. Report the scope and material gaps; do not claim an exhaustive review of uninspected history.

Inspect available conversation captures and their completeness markers, user requests and corrections, Git changes, current code and tests, task results and retained proof. Read the harness instructions, skills, scripts and configuration relevant to the observed behavior, including historical versions when available. Follow evidence links selectively; do not bulk-load unrelated or sensitive conversations. Missing evidence limits conclusions and is not itself proof of failure.

## Judge what happened

Trace each material case from user intent and applicable authority through agent decisions and actions to the delivered result and verification. Distinguish actual artifacts or independent evidence from assistant claims; partial or interrupted captures cannot establish what happened afterward. Current source is authoritative for current behavior; historical instructions and versions determine what the agent actually had at the time when available. If they are unavailable, say so.

Look for both effective practices and costly friction: unnecessary questions or pauses, overlooked user intent, repeated corrections, avoidable rework, scope expansion, weak proof, false completion, and good recovery or autonomy. Check whether a question or pause was required by a user decision, authority, tool permission, external constraint, or missing evidence before calling it unnecessary. Consider counterexamples, successful cases, and current instructions before attributing an outcome to the harness. Do not infer causation merely because a rule and failure coexist.

Separate project-specific defects, proof or environment limitations, model execution, user preferences, and harness issues. A single clear contradiction in an instruction can justify a targeted proposal; otherwise seek recurrence or direct evidence of a reusable cause. If current instructions already address the issue, prefer evaluating whether they were loaded, followed, or enforced over adding duplicate wording. Do not propose a global rule from a one-off preference or unrelated project problem.

## Decide whether to suggest a change

Recommend a change only when the evidence supports a plausible cause and the expected benefit outweighs additional complexity or restrictions. Identify the smallest owner and concrete change, the case it addresses, confidence and material tradeoff, and a realistic motivating and held-out case to evaluate it. For consequential harness changes, use [harness evaluation](../../docs/harness/coding/harness-evaluation.md). Do not treat checklist or wording matches as proof of agent behavior.

It is a valid outcome to recommend **no harness changes**. Say so when observed behavior is acceptable, existing rules already fit, evidence is insufficient, or a change would add more friction than benefit. If evidence is insufficient, say what observation would change the assessment rather than inventing a recommendation. Do not fabricate a fixed number of findings or next steps.

## Report

Lead with the overall assessment, then describe supported strengths and any material problems, with links to concrete evidence. Separate observed fact, inference, and uncertainty. For each worthwhile suggestion, state its owner, expected benefit, tradeoff, and how to check it; distinguish recommendations from applied changes. State relevant capture, runtime, or version limits and whether any proposed validation was actually run. Do not expose credentials, private content, hidden reasoning, or unrelated dialogue.
