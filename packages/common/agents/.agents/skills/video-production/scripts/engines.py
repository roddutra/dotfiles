#!/usr/bin/env python3
"""Fetch the engines' own agent docs, or show where they are.

  engines.py status
  engines.py install [hyperframes|remotion]   also updates an existing copy

The docs go in this skill's data directory, not in any agent's skills folder,
so they neither appear as separate skills nor need to be present for this skill
to load. The engines themselves are npm packages installed per project.
"""

import argparse
import json
import shutil
import subprocess
import sys

import settings

ENGINES = {
    "hyperframes": {
        "source": "heygen-com/hyperframes",
        "entry": "hyperframes",
        "skills": [
            "hyperframes",
            "hyperframes-cli",
            "hyperframes-registry",
            "media-use",
            "reverse-any-video",
            "style-sampling",
            "remotion-to-hyperframes",
        ],
    },
    "remotion": {
        "source": "remotion-dev/skills",
        "entry": "remotion-best-practices",
        "skills": ["remotion-best-practices"],
    },
}


def root():
    return settings.data_dir() / "engines"


def entry_file(name: str):
    return root() / ".agents" / "skills" / ENGINES[name]["entry"] / "SKILL.md"


def status() -> dict:
    result = {}
    for name in ENGINES:
        entry = entry_file(name)
        result[name] = {"docs_installed": entry.is_file(), "read_first": str(entry)}
    return result


def install(names) -> None:
    if not shutil.which("npx"):
        sys.exit("npx is missing. Install Node.js first.")
    root().mkdir(parents=True, exist_ok=True)
    for name in names:
        spec = ENGINES[name]
        # --agent codex writes to .agents/skills, the plain shared layout.
        command = [
            "npx",
            "--yes",
            "skills",
            "add",
            spec["source"],
            "--skill",
            *spec["skills"],
            "--agent",
            "codex",
            "--yes",
        ]
        result = subprocess.run(command, cwd=root(), capture_output=True, text=True, check=False)
        if result.returncode or not entry_file(name).is_file():
            sys.exit(f"Installing the {name} docs failed:\n{(result.stdout + result.stderr)[-2000:]}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    add = sub.add_parser("install")
    add.add_argument("engine", nargs="?", choices=sorted(ENGINES))
    args = parser.parse_args()
    if args.command == "install":
        install([args.engine] if args.engine else list(ENGINES))
    print(json.dumps(status(), indent=2))


if __name__ == "__main__":
    main()
