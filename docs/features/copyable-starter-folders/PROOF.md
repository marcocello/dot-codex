# Direct-copy starter proof

Run `docs/features/copyable-starter-folders/proof/run.sh` from the harness checkout. The runner needs Python, Git, and standard shell tools.

The runner copies each template to a new directory using the documented shell operation. It compares all files with the existing scaffold CLI's output, separately checks the copied dotfiles and setup guide, and verifies that a repeated copy preserves existing work. For the combined web/API project it checks the default copy for absence of CI, copies the optional workflow, and confirms that Git sees the workflow and that the CLI's opt-in output matches it.

The proof checks project creation and content equivalence. Starting each application's stack is covered separately by its runtime checks.
