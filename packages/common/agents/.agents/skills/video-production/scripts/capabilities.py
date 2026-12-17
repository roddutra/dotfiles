#!/usr/bin/env python3
"""Report what this machine can use for video work, as JSON.

Looks at local tools, the two engines and which provider keys are set. Never
prints a key, makes no network calls and does not run key commands, so "set"
means present, not proven to work.
"""

import argparse
import json
import re
import shutil
import subprocess

import engines
import settings

# Local programs, and the capability each one gives.
LOCAL_TOOLS = {
    "ffmpeg": "cut, join, convert, mix",
    "ffprobe": "inspect media",
    "auto-editor": "remove silence",
    "scenedetect": "find shot changes",
    "yt-dlp": "download reference video",
    "whisper-cli": "transcribe, with a model the user already downloaded",
    "codex": "image, through its image tool when signed in",
    "blender": "3D scenes",
    "manim": "maths and diagram animation",
    "magick": "image processing",
    "node": "both engines",
}
LOCAL_BY_CAPABILITY = {
    "transcribe": ["whisper-cli"],
    "image": ["codex"],
}
# Filters that are compiled in or not, depending on the build.
FFMPEG_FILTERS = ["subtitles", "drawtext", "zscale", "loudnorm", "ebur128", "xfade", "vidstabdetect"]
FFMPEG_ENCODERS = ["libx264", "libx265", "prores_ks", "h264_nvenc", "h264_videotoolbox", "h264_vaapi"]


def run(*command: str) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=20, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout


def ffmpeg_features() -> dict:
    def names(listing: str) -> set:
        rows = (line.split() for line in listing.splitlines())
        return {row[1] for row in rows if len(row) > 1}

    filters = names(run("ffmpeg", "-hide_banner", "-filters"))
    encoders = names(run("ffmpeg", "-hide_banner", "-encoders"))
    return {
        "missing_filters": [name for name in FFMPEG_FILTERS if name not in filters],
        "encoders_listed": [name for name in FFMPEG_ENCODERS if name in encoders],
    }


def node_version():
    match = re.match(r"v(\d+)\.(\d+)", run("node", "--version"))
    return (int(match[1]), int(match[2])) if match else None


def report() -> dict:
    config = settings.load()
    found = {name: use for name, use in LOCAL_TOOLS.items() if shutil.which(name)}
    providers = {name: config.key_source(name) for name in settings.PROVIDERS}

    capabilities = {}
    for capability in settings.CAPABILITIES:
        hosted = [n for n, s in settings.PROVIDERS.items() if capability in s["covers"] and providers[n]]
        local = [n for n in LOCAL_BY_CAPABILITY.get(capability, []) if n in found]
        preferred = config.preference(capability)
        entry = {"providers": hosted, "installed_tools": local}
        if preferred:
            entry["preferred"] = preferred
            known = preferred in settings.PROVIDERS or preferred in LOCAL_TOOLS
            if known and preferred not in hosted + local:
                entry["warning"] = f"Preferred {preferred} is not available here for {capability}."
        capabilities[capability] = entry

    node = node_version()
    gpu = run("nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader").strip()
    result = {
        "config": {"path": str(config.path), "exists": config.path.exists()},
        "engines": engines.status(),
        "node": {
            "version": ".".join(map(str, node)) if node else None,
            "ok_for_hyperframes": bool(node and node >= (22, 19)),
        },
        "tools": found,
        "capabilities": capabilities,
    }
    if config.file_error:
        result["config"]["error"] = config.file_error
    if "ffmpeg" in found:
        result["ffmpeg"] = ffmpeg_features()
    if gpu:
        result["nvidia_gpu"] = gpu
    return result


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    print(json.dumps(report(), indent=2))
