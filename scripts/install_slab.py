"""Connect an initialized Slab Codex profile to the primary coding checkout."""

import os
import plistlib
import sys
from pathlib import Path


def profile_for(name: str) -> Path:
    if not name.strip() or name in (".", "..") or "/" in name:
        raise ValueError("Specify a Slab shortcut name without a path.")
    folders = [Path("/Applications"), Path.home() / "Applications"]
    candidates = [
        folder / (name + ".app") / "Contents/Resources/slab-shortcut.plist"
        for folder in folders
    ]
    matches = [path for path in candidates if path.is_file()]
    if len(matches) != 1:
        raise ValueError(f"Expected one Slab shortcut named {name!r} in the Applications folders.")
    with matches[0].open("rb") as stream:
        settings = plistlib.load(stream)
    required = {
        "targetBundleIdentifier": "com.openai.codex",
        "dataMode": "chromiumProfile",
        "launchMode": "clonedIdentity",
    }
    if not isinstance(settings, dict) or any(settings.get(k) != v for k, v in required.items()):
        raise ValueError("Choose a Codex shortcut in copy mode with a separate Chromium profile.")
    environment = settings.get("environment", [])
    if not isinstance(environment, list) or not all(isinstance(v, dict) for v in environment):
        raise ValueError("Invalid shortcut environment.")
    for variable in environment:
        if variable.get("name") in {"HOME", "CODEX_HOME", "CODEX_ELECTRON_USER_DATA_PATH"}:
            raise ValueError("Remove profile path overrides from the Slab shortcut first.")
    data = settings.get("dataPath")
    if not isinstance(data, str) or not data.startswith(("/", "~/")):
        raise ValueError("Use an absolute Slab data directory.")
    profile = Path(data).expanduser() / "Codex"
    if profile.is_symlink() or not profile.is_dir() or not (profile / "skills/.system").is_dir():
        raise ValueError(f"Open the shortcut once to initialize its own profile at {profile}.")
    return profile.resolve()


def install(name: str) -> None:
    root = Path(__file__).resolve().parents[1]
    profile = profile_for(name)
    if profile == root or profile == (Path.home() / ".codex").resolve():
        raise ValueError("The Slab shortcut points at the primary Codex profile.")
    if (Path.home() / ".agents/skills").resolve() != root / "skills":
        raise ValueError("Expose this checkout's skills at ~/.agents/skills with ./install.sh first.")
    for item in ("skills", "skills/.system", "config.toml"):
        if (profile / item).is_symlink():
            raise ValueError(f"Expected a profile-local {item}.")
    override = profile / "AGENTS.override.md"
    if override.exists() or override.is_symlink():
        raise ValueError(f"Local instructions would override the kernel: {override}")
    config = profile / "config.toml"
    template = root / "config.template.toml"
    if not template.is_file() or (config.exists() and not config.is_file()):
        raise ValueError("Check the configuration template and profile config.toml.")
    links = []
    for item in ("AGENTS.md", "docs", "integrations", "scripts", "skills.toml"):
        source, destination = root / item, profile / item
        if not source.exists():
            raise ValueError(f"Missing checkout resource: {source}")
        if destination.is_symlink() and destination.resolve() == source:
            continue
        if destination.exists() or destination.is_symlink():
            raise ValueError(f"Existing profile resource preserved: {destination}")
        links.append((source, destination))

    # Exclusive creation preserves files created after preflight by another process.
    for source, destination in links:
        destination.symlink_to(source)
    if not config.exists():
        content = template.read_bytes()
        with open(config, "xb", opener=lambda path, flags: os.open(path, flags, 0o600)) as stream:
            stream.write(content)
    print(f"Slab coding profile ready: {profile}")


if __name__ == "__main__":
    try:
        install(sys.argv[1])
    except (OSError, ValueError, plistlib.InvalidFileException) as error:
        sys.exit(f"Slab installation failed: {error}")
