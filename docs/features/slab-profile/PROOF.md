# Slab installer verification

Run `proof/run.sh` with Bash and Python 3.11 or later on macOS. A temporary user home contains a disposable checkout, a Slab-format shortcut plist and an initialized profile. The test exercises the real installer and inventory CLI.

- A. Check each link target, change the checkout, add a skill through the inventory and observe the result through the user discovery path.
- B. Run the default installer, seed independent state and run the Slab installer twice. Verify the configuration, profile contents and original links.
- C. Try an invalid name, a missing or incompatible shortcut, a redirected destination and an existing conflicting file. Verify that no partial installation replaces local files.

For a real shortcut also check the installed Codex CLI prompt, profile identity, inventory and gate. The fixture does not simulate account authentication or remote plugin services.
