#!/usr/bin/env python3
"""Create and edit the machine-wide video-production config file.

  config.py init                        create the file (safe to rerun)
  config.py set-key <provider>          store a key from stdin or a hidden prompt
  config.py prefer <capability> <name>  choose a default tool or provider

Keys are never accepted as arguments and never printed.
"""

import argparse
import getpass
import json
import os
import sys

import settings


def template() -> str:
    lines = [
        "# video-production skill: keys and preferences for this machine.",
        "# Everything is optional. Environment variables override this file.",
        "# To fetch a key with a command instead of storing it, use <NAME>_CMD, e.g.",
        "#   FAL_KEY_CMD=op read op://Vault/fal/credential",
        "",
    ]
    for name, spec in settings.PROVIDERS.items():
        lines += [f"# {name}: {', '.join(spec['covers'])}", f"# {spec['key']}="]
    lines += [
        "",
        "# Default choice per capability: a provider above, or a local tool.",
        f"# {', '.join(settings.CAPABILITIES)}",
    ]
    lines += [f"# {settings.PREFERENCE_PREFIX}{name.upper()}=" for name in settings.CAPABILITIES]
    return "\n".join(lines) + "\n"


def set_value(text: str, name: str, value: str) -> str:
    lines = text.splitlines()
    new_line = f"{name}={value}"
    for uncomment in (False, True):
        for index, line in enumerate(lines):
            bare = line.strip().lstrip("#").strip() if uncomment else line.strip().removeprefix("export ")
            if bare.startswith(f"{name}="):
                lines[index] = new_line
                return "\n".join(lines) + "\n"
    return "\n".join([*lines, new_line]) + "\n"


def write_private(path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    temp = path.with_name(path.name + ".tmp")
    descriptor = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w") as handle:
        handle.write(text)
    os.chmod(temp, 0o600)
    temp.replace(path)


def current_text(path) -> str:
    if not path.exists():
        return template()
    if not path.is_file():
        sys.exit(f"{path} is not a regular file (a mounted secrets file, perhaps). Edit it at its source.")
    # Write through a symlink's target, so a linked config stays linked.
    return path.read_text()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    set_key = sub.add_parser("set-key")
    set_key.add_argument("provider", choices=sorted(settings.PROVIDERS))
    prefer = sub.add_parser("prefer")
    prefer.add_argument("capability", choices=settings.CAPABILITIES)
    prefer.add_argument("name")
    args = parser.parse_args()

    path = settings.config_path().resolve()
    created = not path.exists()
    text = current_text(path)
    changed = None
    if args.command == "set-key":
        changed = settings.PROVIDERS[args.provider]["key"]
        prompt = f"{changed} (input hidden): "
        value = (getpass.getpass(prompt) if sys.stdin.isatty() else sys.stdin.read()).strip()
        if not value or any(ch.isspace() for ch in value):
            sys.exit("No key was provided, or it contains whitespace.")
        text = set_value(text, changed, value)
    elif args.command == "prefer":
        changed = f"{settings.PREFERENCE_PREFIX}{args.capability.upper()}"
        if not args.name.strip() or any(ch.isspace() for ch in args.name):
            sys.exit("Give one tool or provider name without spaces.")
        text = set_value(text, changed, args.name)
    write_private(path, text)
    print(json.dumps({"ok": True, "path": str(path), "created": created, "set": changed}))


if __name__ == "__main__":
    main()
