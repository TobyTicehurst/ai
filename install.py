#!/usr/bin/env python3
"""Install this repository into a Claude Code config folder.

  python3 install.py                       # into $CLAUDE_CONFIG_DIR or ~/.claude
  python3 install.py --config-dir DIR      # into another account's folder
  python3 install.py --speak               # also add the read-aloud hook

Safe to run again. Run it again after `git pull` on Windows, where skills are copied.
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent


def install_claude_md(target):
    """Add one import line, so `git pull` updates the rules with no reinstall."""
    line = f"@{(REPO / 'global' / 'CLAUDE.md').as_posix()}"
    path = target / "CLAUDE.md"
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    if line in existing:
        return "already imported"
    sep = "" if not existing or existing.endswith("\n") else "\n"
    path.write_text(existing + sep + line + "\n", encoding="utf-8")
    return "import added"


def install_skill(src, dest):
    """Link where the OS allows it, copy where it does not."""
    if dest.is_symlink():
        if dest.resolve() == src.resolve():
            return "already linked"
        dest.unlink()
    elif dest.exists():
        if not (dest / ".installed-from-ai-repo").exists():
            return "SKIPPED: a different skill with this name exists"
        shutil.rmtree(dest)
    try:
        dest.symlink_to(src, target_is_directory=True)
        return "linked"
    except OSError:
        shutil.copytree(src, dest)
        (dest / ".installed-from-ai-repo").touch()
        return "copied"


def update_settings(target, speak):
    path = target / "settings.json"
    settings = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    notes = []
    if speak:
        python = "python" if os.name == "nt" else "python3"
        command = f'{python} "{(REPO / "hooks" / "speak.py").as_posix()}"'
        stop = settings.setdefault("hooks", {}).setdefault("Stop", [])
        present = any(h.get("command") == command
                      for group in stop for h in group.get("hooks", []))
        if present:
            notes.append("read-aloud hook already present")
        else:
            stop.append({"hooks": [{"type": "command", "command": command, "async": True}]})
            notes.append("read-aloud hook added")
    if notes:
        if path.exists():
            shutil.copy2(path, path.with_name("settings.json.bak"))
        path.write_text(json.dumps(settings, indent=4) + "\n", encoding="utf-8")
    return notes


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config-dir", type=Path,
                        default=Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")))
    parser.add_argument("--speak", action="store_true", help="add the read-aloud Stop hook")
    args = parser.parse_args()

    target = args.config_dir.expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    print(f"Installing into {target}")

    print(f"  CLAUDE.md: {install_claude_md(target)}")

    (target / "skills").mkdir(exist_ok=True)
    for src in sorted((REPO / "skills").iterdir()):
        if src.is_dir():
            print(f"  skill {src.name}: {install_skill(src, target / 'skills' / src.name)}")

    for note in update_settings(target, args.speak):
        print(f"  settings.json: {note}")


if __name__ == "__main__":
    sys.exit(main())
