#!/usr/bin/env bash
set -euo pipefail
fixture=$(mktemp -d)
export HOME="$fixture"
trap 'rm -rf "$HOME"' EXIT
unset CODEX_HOME
repo="$HOME/shared checkout"
mkdir -p "$repo/scripts" "$repo/skills" "$repo/docs" "$repo/integrations"
cp install.sh config.template.toml AGENTS.md "$repo/"
cp scripts/skill_inventory.py "$repo/scripts/"
cp scripts/install_slab.py "$repo/scripts/"
printf 'schema = 1\nskills = []\n' > "$repo/skills.toml"
cd "$repo"
./install.sh
[[ "$HOME/.codex" -ef "$repo" && "$HOME/.agents/skills" -ef "$repo/skills" ]]
printf 'private\n' > config.toml
./install.sh
[[ $(cat config.toml) == private ]]
profile="$HOME/Other Disk/Second Profile/Codex"
shortcut="$HOME/Applications/Slab Fixture 2.app"
mkdir -p "$profile/skills/.system" "$shortcut/Contents/Resources"
printf 'keep\n' > "$profile/skills/.system/test"
printf 'independent\n' > "$profile/auth.json"
printf 'session\n' > "$profile/state.sqlite"
plist="$shortcut/Contents/Resources/slab-shortcut.plist"
make_config() {
    python3 - "$plist" "$1" "$2" <<'PY'
import plistlib, sys
with open(sys.argv[1], 'wb') as f:
    plistlib.dump(dict(targetBundleIdentifier=sys.argv[2], launchMode='clonedIdentity',
                       dataMode='chromiumProfile', dataPath=sys.argv[3]), f)
PY
}
reject() {
    if ./install.sh --slab "$1"; then exit 1; fi
    [[ ! -e "$profile/AGENTS.md" && ! -e "$profile/config.toml" ]]
}
reject '../Slab Fixture 2'
reject 'Missing shortcut'
make_config other.app "${profile%/Codex}"
reject 'Slab Fixture 2'
make_config com.openai.codex '~/Other Disk/Second Profile'
mkdir "$profile/../redirect"
ln -s "$repo" "$profile/../redirect/Codex"
make_config com.openai.codex '~/Other Disk/Second Profile/redirect'
reject 'Slab Fixture 2'
make_config com.openai.codex '~/Other Disk/Second Profile'
printf 'local instructions\n' > "$profile/AGENTS.override.md"
reject 'Slab Fixture 2'
mv "$profile/AGENTS.override.md" "$profile/kept-instructions"
# Preflight the full set before publishing any links.
printf 'local\n' > "$profile/scripts"
reject 'Slab Fixture 2'
[[ $(cat "$profile/scripts") == local ]]
mv "$profile/scripts" "$profile/kept"
./install.sh --slab 'Slab Fixture 2'
for item in AGENTS.md scripts docs integrations skills.toml; do
    [[ "$profile/$item" -ef "$repo/$item" ]]
done
cmp config.template.toml "$profile/config.toml"
[[ ! "$profile/config.toml" -ef config.template.toml ]]
printf 'local\n' > "$profile/config.toml"
./install.sh --slab 'Slab Fixture 2'
[[ $(cat "$profile/config.toml") == local && $(cat config.toml) == private ]]
[[ $(cat "$profile/auth.json") == independent && $(cat "$profile/state.sqlite") == session ]]
[[ $(cat "$profile/skills/.system/test") == keep && ! -L "$profile/skills" ]]
printf 'edited\n' >> AGENTS.md
[[ $(tail -1 "$profile/AGENTS.md") == edited ]]
mkdir skills/probe
printf '%s\n' '---' 'name: probe' 'description: Local check' '---' > skills/probe/SKILL.md
export CODEX_HOME="$profile"
"${CODEX_HOME:-$HOME/.codex}/scripts/skill_inventory.py" add probe --kind owned --path probe
grep -q 'name = "probe"' skills.toml
[[ -L "$profile/skills.toml" && "$HOME/.agents/skills/probe/SKILL.md" -ef skills/probe/SKILL.md ]]
echo 'Slab profile checks passed'
