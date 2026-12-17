#!/usr/bin/env python3
"""Check a rendered video and save stills to look at. Prints JSON.

  qc.py out.mp4 --size 1920x1080 --fps 30 --duration 15 --lufs -14 --sheet sheet.png
  qc.py out.mp4 --frames 0.5,3.2,14.9 --frames-dir stills/

"problems" are misses against what was asked or faults that show on playback.
"look_at" lists passages that may be deliberate: held frames, black, silence.
Exits 1 when there are problems.
"""

import argparse
import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def run(command: list) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, text=True, check=False)


def probe(path: str) -> dict:
    result = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    if result.returncode:
        sys.exit(f"ffprobe could not read {path}: {result.stderr.strip()}")
    return json.loads(result.stdout)


def number(value):
    """A finite float, or None. ffmpeg reports silence as -inf."""
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return parsed if math.isfinite(parsed) else None


def spans(log: str, name: str, total: float) -> list:
    """Start and end pairs from a detect filter's log."""
    starts = [float(v) for v in re.findall(rf"{name}_start:\s*(-?[\d.]+)", log)]
    ends = [float(v) for v in re.findall(rf"{name}_end:\s*(-?[\d.]+)", log)]
    ends += [total] * (len(starts) - len(ends))
    return [[round(max(s, 0), 2), round(e, 2)] for s, e in zip(starts, ends)]


def analyse(path: str, duration: float, has_video: bool, has_audio: bool) -> dict:
    command = ["ffmpeg", "-hide_banner", "-nostats", "-i", path]
    if has_video:
        command += ["-map", "0:v:0", "-vf", "blackdetect=d=0.1:pix_th=0.05,freezedetect=n=-60dB:d=2"]
    if has_audio:
        command += ["-map", "0:a:0", "-af", "silencedetect=n=-50dB:d=1,loudnorm=I=-14:TP=-1:LRA=11:print_format=json"]
    result = run([*command, "-f", "null", "-"])
    log = result.stderr
    if result.returncode:
        sys.exit(f"ffmpeg could not decode {path}:\n{log[-1500:]}")
    found = {
        "black": spans(log, "black", duration),
        "held_frames": spans(log, "freeze", duration),
        "silence": spans(log, "silence", duration),
    }
    block = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", log)
    if block:
        measured = json.loads(block[0])
        found["lufs"] = number(measured["input_i"])
        found["true_peak_db"] = number(measured["input_tp"])
    return found


def still(path: str, time: float, target: Path) -> bool:
    target.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{time:.3f}", "-i", path, "-frames:v", "1", str(target)])
    return target.is_file() and target.stat().st_size > 0


def sheet(path: str, duration: float, target: Path, columns: int, rows: int) -> list:
    """A grid of evenly spaced frames. Returns each tile's time, in reading order."""
    count = columns * rows
    times = [round(duration * (index + 0.5) / count, 2) for index in range(count)]
    target.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-v", "error", "-y"]
    for time in times:
        command += ["-ss", f"{time}", "-i", path]
    scaled = "".join(f"[{i}:v:0]trim=end_frame=1,scale=480:-2,setsar=1[t{i}];" for i in range(count))
    layout = "|".join(
        f"{'+'.join(['w0'] * (i % columns)) or 0}_{'+'.join(['h0'] * (i // columns)) or 0}" for i in range(count)
    )
    graph = scaled + "".join(f"[t{i}]" for i in range(count)) + f"xstack=inputs={count}:layout={layout}"
    result = run([*command, "-filter_complex", graph, "-frames:v", "1", str(target)])
    if result.returncode:
        sys.exit(f"Could not build the contact sheet: {result.stderr[-1000:]}")
    return times


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video")
    parser.add_argument("--size", help="Expected WIDTHxHEIGHT")
    parser.add_argument("--fps", type=float)
    parser.add_argument("--duration", type=float, help="Expected seconds")
    parser.add_argument("--lufs", type=float, help="Expected integrated loudness")
    parser.add_argument("--silent", action="store_true", help="No sound is expected")
    parser.add_argument("--sheet", type=Path, help="Write a contact sheet PNG here")
    parser.add_argument("--tiles", default="4x3", help="Contact sheet grid, columns x rows")
    parser.add_argument("--frames", help="Comma-separated seconds to save at full size")
    parser.add_argument("--frames-dir", type=Path, default=Path("."))
    args = parser.parse_args()

    info = probe(args.video)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    duration = float(info["format"].get("duration", 0))
    problems = []
    result = {"file": args.video, "duration": round(duration, 3)}

    if video:
        fps = float(Fraction(video["avg_frame_rate"])) if video["avg_frame_rate"] != "0/0" else 0.0
        size = f"{video['width']}x{video['height']}"
        result["video"] = {
            "size": size,
            "fps": round(fps, 3),
            "codec": video["codec_name"],
            "pixel_format": video.get("pix_fmt"),
            "colour": video.get("color_space", "untagged"),
        }
        if args.size and size != args.size.lower():
            problems.append(f"Size is {size}, asked for {args.size}.")
        if args.fps and abs(fps - args.fps) > 0.02:
            problems.append(f"Frame rate is {fps:.3f}, asked for {args.fps:g}.")
        if video["codec_name"] == "h264" and video.get("pix_fmt") not in ("yuv420p", "yuvj420p"):
            problems.append(f"H.264 in {video.get('pix_fmt')} does not play everywhere. Export yuv420p.")
    else:
        problems.append("There is no video stream.")

    if audio:
        result["audio"] = {
            "codec": audio["codec_name"],
            "channels": audio["channels"],
            "sample_rate": int(audio["sample_rate"]),
        }
        lengths = [float(s["duration"]) for s in (video, audio) if s and s.get("duration")]
        if len(lengths) == 2 and abs(lengths[0] - lengths[1]) > 0.25:
            problems.append(f"Picture runs {lengths[0]:.2f} s and sound {lengths[1]:.2f} s.")
    elif not args.silent:
        problems.append("There is no audio stream. Pass --silent if that is intended.")

    if args.duration is not None and abs(duration - args.duration) > 0.1:
        problems.append(f"Length is {duration:.2f} s, asked for {args.duration:g} s.")

    found = analyse(args.video, duration, bool(video), bool(audio)) if video or audio else {}
    if audio:
        result["audio"]["lufs"] = found.pop("lufs", None)
        result["audio"]["true_peak_db"] = peak = found.pop("true_peak_db", None)
        loudness = result["audio"]["lufs"]
        if loudness is None and not args.silent:
            problems.append("The audio stream is silent.")
        if args.lufs is not None and loudness is not None and abs(loudness - args.lufs) > 1:
            problems.append(f"Loudness is {loudness:.1f} LUFS, asked for {args.lufs:g}.")
        if peak is not None and peak > -0.5:
            problems.append(f"True peak is {peak:.1f} dBTP and may clip. Keep it at -1 or lower.")
    result["look_at"] = {name: value for name, value in found.items() if value}

    if args.sheet and video:
        columns, rows = (int(v) for v in args.tiles.lower().split("x"))
        times = sheet(args.video, duration, args.sheet, columns, rows)
        result["sheet"] = {"path": str(args.sheet), "tile_times": times}
    if args.frames and video:
        result["frames"] = []
        for value in args.frames.split(","):
            time = float(value)
            target = args.frames_dir / f"frame-{time:08.3f}.png"
            if still(args.video, time, target):
                result["frames"].append(str(target))
            else:
                problems.append(f"No frame at {time:g} s.")

    result["problems"] = problems
    print(json.dumps(result, indent=2))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
