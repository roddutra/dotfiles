#!/usr/bin/env python3
"""Run a command with the named providers' keys in its environment.

  with_keys.py fal,elevenlabs -- python3 make_clip.py

Only the named keys are added, so a tool sees no more than it needs. The key
never appears in the command line or in this script's output.
"""

import os
import sys

import settings


def main() -> None:
    arguments = sys.argv[1:]
    if "--" not in arguments or arguments.index("--") != 1 or len(arguments) < 3:
        sys.exit(__doc__)
    names = [name for name in arguments[0].split(",") if name]
    unknown = [name for name in names if name not in settings.PROVIDERS]
    if unknown or not names:
        sys.exit(f"Unknown provider {', '.join(unknown) or '(none given)'}. Use: {', '.join(settings.PROVIDERS)}.")
    config = settings.load()
    environment = dict(os.environ)
    try:
        for name in names:
            environment[settings.PROVIDERS[name]["key"]] = config.key_value(name)
    except settings.ConfigError as exc:
        sys.exit(str(exc))
    command = arguments[2:]
    try:
        os.execvpe(command[0], command, environment)
    except OSError as exc:
        sys.exit(f"Could not run {command[0]}: {exc.strerror}")


if __name__ == "__main__":
    main()
