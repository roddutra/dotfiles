"""Configuration shared by the video-production scripts.

Keys keep the names each provider's own tools read, so they work unchanged when
passed to a child process. They come from the environment first, then from one
machine-wide file. Nothing else is read: no project .env, no other skill's file.
"""

import os
import shlex
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

# What a provider covers is stable enough to list. Model names are not, so the
# references say how to look them up instead.
PROVIDERS = {
    "elevenlabs": {
        "key": "ELEVENLABS_API_KEY",
        "covers": ["voice", "transcribe", "sfx", "music"],
    },
    "gemini": {
        "key": "GEMINI_API_KEY",
        "aliases": ["GOOGLE_API_KEY"],
        "covers": ["image", "video", "voice", "music", "transcribe"],
    },
    "openai": {"key": "OPENAI_API_KEY", "covers": ["image", "voice", "transcribe"]},
    "fal": {
        "key": "FAL_KEY",
        "covers": ["image", "video", "avatar", "lipsync", "voice", "music", "sfx", "transcribe"],
    },
    "replicate": {
        "key": "REPLICATE_API_TOKEN",
        "covers": ["image", "video", "lipsync", "voice", "music", "transcribe"],
    },
    "runway": {"key": "RUNWAYML_API_SECRET", "covers": ["video", "image", "avatar", "voice", "music", "sfx"]},
    "xai": {"key": "XAI_API_KEY", "covers": ["image", "video", "voice", "transcribe"]},
    "heygen": {
        "key": "HEYGEN_API_KEY",
        "covers": ["avatar", "lipsync", "voice", "video", "translate", "music", "sfx"],
    },
    "pexels": {"key": "PEXELS_API_KEY", "covers": ["stock"]},
}

CAPABILITIES = [
    "image",
    "video",
    "avatar",
    "lipsync",
    "translate",
    "voice",
    "music",
    "sfx",
    "transcribe",
    "stock",
]

PREFERENCE_PREFIX = "VIDEO_PRODUCTION_PREFER_"


class ConfigError(Exception):
    pass


def config_path() -> Path:
    override = os.environ.get("VIDEO_PRODUCTION_CONFIG")
    if override:
        return Path(override).expanduser()
    base = os.environ.get("XDG_CONFIG_HOME") or "~/.config"
    return Path(base).expanduser() / "video-production" / "config.env"


def data_dir() -> Path:
    base = os.environ.get("XDG_DATA_HOME") or "~/.local/share"
    return Path(base).expanduser() / "video-production"


def parse_env(text: str) -> dict:
    values = {}
    for raw in text.splitlines():
        line = raw.strip().removeprefix("export ").strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if value:
            values[name.strip()] = value
    return values


@dataclass
class Settings:
    path: Path
    file_values: dict = field(default_factory=dict)
    file_error: str = ""

    def lookup(self, name: str):
        """(value, source) for a setting; the environment wins over the file."""
        if os.environ.get(name):
            return os.environ[name], "environment"
        if self.file_values.get(name):
            return self.file_values[name], "config file"
        return None, None

    def key_source(self, provider: str):
        """Where a provider's key comes from, without running a key command."""
        spec = PROVIDERS[provider]
        for name in [spec["key"], *spec.get("aliases", [])]:
            _, source = self.lookup(name)
            if source:
                return source
        if self.file_values.get(f"{spec['key']}_CMD"):
            return "key command"
        return None

    def key_value(self, provider: str) -> str:
        spec = PROVIDERS[provider]
        for name in [spec["key"], *spec.get("aliases", [])]:
            value, _ = self.lookup(name)
            if value:
                return value
        command = self.file_values.get(f"{spec['key']}_CMD")
        if not command:
            raise ConfigError(f"No key for {provider}: set {spec['key']} in {self.path} or the environment.")
        try:
            result = subprocess.run(shlex.split(command), capture_output=True, text=True, timeout=120, check=False)
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            raise ConfigError(f"The key command for {provider} did not run: {type(exc).__name__}.") from None
        value = result.stdout.strip()
        if result.returncode or not value:
            raise ConfigError(
                f"The key command for {provider} failed (exit {result.returncode}). "
                "Do not retry it blindly: an approval may have been missed."
            )
        return value

    def preference(self, capability: str):
        value, _ = self.lookup(f"{PREFERENCE_PREFIX}{capability.upper()}")
        return value


def load() -> Settings:
    path = config_path()
    if not path.exists():
        return Settings(path)
    try:
        return Settings(path, parse_env(path.read_text()))
    except (OSError, UnicodeDecodeError) as exc:
        return Settings(path, file_error=f"{type(exc).__name__}: could not read {path}")
