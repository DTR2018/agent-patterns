"""Register every uv project in this repo with VS Code's Python Environments extension.

Each folder that has a pyproject.toml is its own uv project with its own .venv.
VS Code only uses the right .venv for a folder if that folder is listed under
"python-envs.pythonProjects" in .vscode/settings.json. This script finds every
project and rewrites that list, so you don't have to maintain it by hand.

Run it from anywhere after creating a new project (uv init) or removing one:

    uv run --no-project python scripts/sync_vscode_projects.py

Other settings in .vscode/settings.json are kept. Existing project entries keep
their own envManager and packageManager values; new ones get the defaults below.
Entries for folders that no longer have a pyproject.toml are removed.
"""

import json
import sys
from pathlib import Path

# The repo root is the folder above scripts/.
REPO_ROOT = Path(__file__).resolve().parent.parent
SETTINGS_FILE = REPO_ROOT / ".vscode" / "settings.json"
SETTING_KEY = "python-envs.pythonProjects"

# Folders never searched: virtual environments, dependencies and tool caches.
SKIP_DIRS = {".venv", "venv", "node_modules", "__pycache__", "dist", "build"}

DEFAULT_ENTRY = {
    "envManager": "ms-python.python:venv",
    "packageManager": "ms-python.python:pip",
}


def find_projects() -> list[str]:
    """Return the repo-relative path of every folder containing a pyproject.toml."""
    projects = []
    for pyproject in REPO_ROOT.rglob("pyproject.toml"):
        relative = pyproject.parent.relative_to(REPO_ROOT)
        # Skip anything inside a skipped or hidden folder (.git, .venv, ...).
        if any(part in SKIP_DIRS or part.startswith(".") for part in relative.parts):
            continue
        # A pyproject.toml at the repo root itself would be "."; VS Code
        # expects forward slashes on every platform.
        projects.append(relative.as_posix() or ".")
    return sorted(projects)


def load_settings() -> dict:
    """Read .vscode/settings.json, or start empty if it doesn't exist yet."""
    if not SETTINGS_FILE.exists():
        return {}
    text = SETTINGS_FILE.read_text(encoding="utf-8")
    if not text.strip():
        return {}
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        # VS Code allows comments and trailing commas in settings.json, but
        # Python's json module does not. Stop rather than lose anything.
        sys.exit(
            f"Could not parse {SETTINGS_FILE} ({e}).\n"
            "Remove comments and trailing commas from it, then run this again."
        )


def main() -> None:
    settings = load_settings()

    # Keep each existing entry's own settings, keyed by its path.
    existing = {
        entry["path"]: entry
        for entry in settings.get(SETTING_KEY, [])
        if isinstance(entry, dict) and "path" in entry
    }

    projects = find_projects()
    settings[SETTING_KEY] = [
        existing.get(path, {"path": path, **DEFAULT_ENTRY}) for path in projects
    ]

    SETTINGS_FILE.parent.mkdir(exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")

    added = sorted(set(projects) - set(existing))
    removed = sorted(set(existing) - set(projects))
    print(f"{len(projects)} projects listed in {SETTINGS_FILE.relative_to(REPO_ROOT)}")
    for path in added:
        print(f"  + {path}")
    for path in removed:
        print(f"  - {path}")


if __name__ == "__main__":
    main()
