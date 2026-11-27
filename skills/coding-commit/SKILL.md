---
name: coding-commit
description: Create coherent local Conventional Commits or draft messages from repository changes. Require a privacy audit of selected changes before commits in public repositories; optional for private repositories. Use for commit, commit-message, or explicit push requests; push only when requested.
---

# Commit

Read [Coding writing](../../docs/harness/coding/writing.md) once per task and apply it to specifications, proof, reports, and human interaction.

Purpose: inspect repository changes, select scope from the user's current request and Git state, plan coherent change sets, stage selected files, write clear Conventional Commit messages, and create one or more local commits when the user asks to commit. Push existing commits when explicitly requested.

Committing is a supporting action, not a new feature workflow or a completion verdict. Preserve the active lifecycle’s acceptance and retained evidence; do not reopen proof or claim a feature complete solely because a commit succeeds. Existing private conversation captures, including `docs/interactions`, may be committed in a confirmed private repository with no intended public release, subject to the normal scope and ignore rules below. For public repositories, intended public releases, or unknown visibility, keep private dialogue out of commits and reference its retained capture instead.

## Default behavior
- Keep commits local by default. An explicit push request authorizes pushing the requested branch without asking for confirmation again, subject to higher-priority instructions and runtime permissions.
- Create local commits only on an explicit request. A bare `$coding-commit` invocation, including a lone app-generated skill link, is an explicit request to commit the full non-ignored change set locally. Inspect it and proceed without asking which Git action to take.
- If accompanying text requests only a draft message, a push of existing commits, or narrower scope, follow it. A bare invocation never authorizes a push.
- If the user only asks for a commit message, do not stage files and do not commit.
- Task provenance is not a commit-scope boundary. Changes may predate the current task or come from other tasks, chats, agents, or sessions.
- Apply commit scope in this order:
  - Explicit scope: when the user names paths, a concern, an existing staged selection, or another clear subset, include only the named paths or concern.
  - Unscoped commit request: when the user asks to commit without narrowing the scope, include the complete repository change set: staged changes, unstaged changes, and relevant non-ignored untracked files.
- Treat repository ignore rules as an explicit scope boundary. Never stage an ignored path, never use `git add -f` or `git add --force`, and never use another command or option to bypass ignore rules.
- A request to commit all changes does not authorize overriding ignore rules. If the user explicitly names an ignored path, explain that it is ignored and require an explicit instruction to change the repository's ignore policy before staging it normally.
- If an ignored path is already staged, do not commit it. Report the conflict and ask before changing ambiguous user staging unless the current request already authorizes unstaging it.
- Do not exclude, refuse, or request confirmation for a change solely because it predates or is unrelated to the current task.
- Choose the smallest number of commits that keeps each commit coherent, independently understandable, and reviewable.
- Create one commit when the requested changes form one concern, even when that concern spans several files.
- Create multiple commits when the selected repository scope contains independently meaningful concerns that can be separated without leaving a misleading or broken intermediate state.
- Keep each concern's dependent implementation, tests, documentation, and non-ignored retained proof artifacts in the same commit. Do not split by file type merely to produce more commits.
- Stage selected files for each commit group; do not use `git add .`.
- Before creating a commit in a public repository or for an intended public release, invoke [coding-privacy-audit](../coding-privacy-audit/SKILL.md) in its before-commit mode on that group's exact staged content and proposed commit message. For a confirmed private repository, this audit is optional unless requested or a specific disclosure concern warrants it. Message-only drafts and push-only requests do not create a commit and do not require this check.
- For a feature commit, stage official failed, timed-out, interrupted, and passing directories under that feature's `proof/runs/` only when repository ignore rules allow them. Ignore rules take precedence over proof-retention guidance.
- Preserve an explicit existing staged selection. Treat a coherent staged set as the first or only commit group; if it mixes concerns and splitting it would require rewriting ambiguous user staging, ask before reorganizing it.
- After applying the explicit-versus-unscoped rules, ask only when the user's stated scope conflicts with the repository state or when proceeding would require rewriting ambiguous staging. Do not ask merely because selected changes came from outside the current task.
- Inspect both staged and unstaged changes in the selected scope before deciding the commit plan. If the worktree is clean, inspect the most recent commit.
- Default to a short full commit message: subject, blank line, then one compact paragraph.
- Make the subject clear enough for a reviewer scanning history to understand the actual change.
- Keep the subject lowercase, imperative, specific, concise, and without a trailing period.
- Keep the subject line at 72 characters or less; prefer 50-60 when clarity is not lost.
- Add a scope only when one area clearly owns the change.
- Avoid vague summaries such as `update changes`, `fix stuff`, `misc cleanup`, or `improve code`.
- The body paragraph should explain why the change matters, what behavior or guidance changed, or any reviewer-relevant constraint instead of restating the diff.
- Keep the body to one compact paragraph unless the user asks for more detail or footers are needed.
- Omit the body only when the user explicitly asks for a subject-only answer.
- Give every planned commit its own honest message describing only that group.
- Prefer one coherent commit over artificial file-by-file, implementation-versus-test, or formatting-only fragmentation.

## Workflow
1. Inspect the change set in this order:
   - `git status --short`
   - `git status --short --ignored` when untracked or generated artifacts may be relevant, so ignored paths are identified and excluded.
   - For staged changes: `git diff --cached --stat` then `git diff --cached`
   - For unstaged changes: `git diff --stat` then `git diff`
   - Inspect relevant untracked files named by `git status --short` without broad staging.
   - If no staged, unstaged, or untracked change exists: `git show --stat --format=medium HEAD`
2. Decide the operation:
   - Push-only request: follow Explicit Push below; do not stage files or create extra commits.
   - Message-only request: plan the coherent group or groups, draft every message, and stop without changing Git state.
   - Explicitly scoped commit request: continue with only the named paths, concern, staged selection, or other clear subset.
   - Unscoped commit request: continue with the complete staged, unstaged, and relevant non-ignored untracked repository change set, regardless of which task produced it.
3. Partition the selected scope into commit groups before staging:
   - Use the smallest number of groups that gives each commit one clear purpose.
   - Keep dependent implementation, tests, documentation, migrations, configuration, and retained proof together.
   - Order dependent groups so every intermediate commit is coherent and reviewable.
   - Preserve a coherent staged selection; ask before reorganizing ambiguous staged work.
4. Classify each commit group using Conventional Commits:
   - `feat`: new capability or visible enhancement
   - `fix`: bug fix or behavior correction
   - `docs`: documentation-only change
   - `refactor`: structural change without behavior change
   - `test`: tests only
   - `perf`: performance improvement
   - `build`: build, packaging, or dependency tooling
   - `ci`: CI or automation pipeline change
   - `style`: formatting-only change
   - `chore`: maintenance work that does not fit the categories above
5. Reserve `!` and `BREAKING CHANGE:` for explicit breaking changes supported by the diff.
6. Write each message as `<type>[optional scope]: <description>`.
7. Describe the outcome, not the mechanics. Prefer concrete nouns and verbs from the diff over broad verbs like `update`, `change`, or `improve`.
8. For each commit group:
   - Stage selected files only when committing; stage only that group's explicit paths with `git add <path>...`.
   - Never pass `-f` or `--force` to `git add`. If normal `git add` refuses a path because it is ignored, exclude it and follow the ignore-policy rules above.
   - If the group is already staged, preserve its index content and do not stage later unstaged edits from the same paths.
   - Use `git add -p` only when partial-file staging is needed and interactive use is practical.
   - If a safe partial-file split is impractical, keep the inseparable concern in one commit instead of forcing a split.
   - Do not stage unrelated files just because they are present.
   - Before committing, inspect `git diff --cached --stat` and inspect `git diff --cached` to confirm the index contains exactly that group and no ignored path is being newly introduced. Avoid echoing secret-bearing lines into user-visible output.
   - Establish the intended repository's visibility using available host metadata or other reliable evidence; do not infer privacy from an authenticated URL or failed anonymous request. If visibility remains unknown, apply the public-repository audit requirement and report the uncertainty.
   - For a public repository or intended public release, invoke `coding-privacy-audit` in before-commit mode. Check the exact staged version, relevant exports and context, and proposed message/metadata. Do not turn this into a full unrelated history audit. Reuse earlier inspection only when the selected content and context still match; recheck affected material after staging, content, or message changes.
   - For a public repository, intended public release, or unknown visibility, do not commit a group containing confirmed credentials, unintended private information, or unresolved material disclosure concerns. Explain the affected scope with masked evidence and obtain any missing cleanup authority or publication decision without silently rewriting user staging. In a confirmed private repository with no intended public release, report discovered credentials or other material disclosure concerns with masked evidence, but do not block the requested commit solely because of those findings. Unchanged historical findings are reported separately and do not by themselves block a safe correction or unrelated commit.
   - GitGuardian is used when available with authorized access. If unavailable, complete the local privacy/secret review, state that GitGuardian was not used and why, and proceed when that review finds no unresolved disclosure concern. Scanner unavailability alone is not a new approval gate.
   - Run `git commit` with that group's final message to create that group's commit.
   - After each commit, re-run `git status --short` and confirm the remaining changes still match the plan.
9. If staging or committing fails, resolve the current group's failure before proceeding to later groups:
   - For an explicit sandbox permission denial writing Git metadata (for example, `.git/index.lock` with `Operation not permitted`), use the runtime's supported approval/escalation flow for the same scoped Git command when available. The user's commit request authorizes the local operation, but does not bypass runtime approval. Explain that the sandbox denied Git metadata writes; do not stop before attempting the available approval flow.
   - Before retrying, inspect Git status and, after a failed commit, HEAD to establish whether the operation took effect. Preserve the planned index content and avoid duplicate commits.
   - Do not delete lock files, change filesystem permissions, relocate Git metadata, or weaken the sandbox to work around a denial. A lock that already exists is a different error and requires diagnosis.
   - If approval is rejected or unavailable, or another failure remains unresolved, stop and report commits already created, the exact remaining issue, and any approval-review rejection reason.
10. Push only when explicitly requested, following Explicit Push below.

## Explicit Push

- Inspect the current branch, configured upstream/remote, and outgoing commits. Use the user’s specified destination or the unambiguous configured upstream; ask only when the destination cannot be established.
- Push only the selected branch with an explicit remote and refspec. A normal push request does not authorize force-pushing, deleting remote refs, pushing all branches/tags, or changing remote configuration.
- Use the supported permission flow if the sandbox blocks the authorized push. Higher-priority prohibitions still apply; do not bypass them.
- On rejection, inspect the cause and report it; do not automatically force-push or rewrite history. After success, verify that the remote branch points to the intended commit and report the destination and result.

## Output
- For a one-message request, output only the final commit message in a `text` fence: subject, blank line, and one compact paragraph.
- For a multi-message request, list the planned messages in creation order using one labeled `text` fence per commit.
- For a subject-only request, output only the final subject line in backticks.
- For a full-message request with footers, include the subject, body, and footer.
- For completed local commits, report every commit hash and message in creation order. Do not suggest pushing unless the user asks.
- For public-repository commits, also give a concise privacy-review result and explicitly state whether GitGuardian was used, partially used, or not used, including the reason for a scanner gap. If the review blocks a commit, report the masked finding and decision needed instead of claiming that commit was created. This disclosure applies even when the remaining commit output is terse.
- For a requested push, report the remote branch and verified result, or the exact blocker.
- Do not add explanation unless the user asks for it.

## Examples
```text
feat(auth): add passkey sign-in fallback

Describe the sign-in behavior now covered and why the fallback matters for users.
```

```text
feat(skills): add autonomous execution guidance

Add Goal-based execution guidance and commit-message defaults so Codex can run repeatable checks and draft reviewer-friendly commit messages.
```

For two independently reviewable concerns:

```text
fix(parser): reject incomplete provider responses

Fail closed when a provider omits required fields so invalid data cannot enter the normal processing path.
```

```text
docs(parser): document provider failure handling

Explain the observable error behavior and recovery boundary for operators integrating the provider.
```
