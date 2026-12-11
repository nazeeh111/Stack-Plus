#!/usr/bin/env python3
"""Seek a local video at selected times and report the decoded frame timestamps."""
import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


MAX_SAMPLES = 8
MAX_EDGE = 960
DEMUXERS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi"
INPUT_OPTIONS = [
    "-protocol_whitelist", "file", "-format_whitelist", DEMUXERS,
    "-probesize", "5000000", "-analyzeduration", "3000000",
]
TIME_BASE = re.compile(r"config in time_base:\s*(\d+)/(\d+)")
FIRST_FRAME = re.compile(r"\bn:\s*0\s+pts:\s*(-?\d+)\s+pts_time:")


def time_argument(value):
    if not re.fullmatch(r"(?:\d{1,7}|(?:\d{1,3}:)?\d{1,2}:\d{1,2})(?:\.\d{1,6})?", value):
        raise argparse.ArgumentTypeError("use seconds, MM:SS, or HH:MM:SS, with at most 6 decimals")
    segments = [Decimal(part) for part in value.split(":")]
    if len(segments) > 1 and any(part >= 60 for part in segments[1:]):
        raise argparse.ArgumentTypeError("minutes and seconds after a colon must be below 60")
    seconds = Decimal(0)
    for part in segments:
        seconds = seconds * 60 + part
    return seconds


def installed_tools():
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if ffmpeg and ffprobe:
        return [ffmpeg], [ffprobe]
    launcher = shutil.which("stackplus-media")
    if launcher:
        return [launcher, "ffmpeg"], [launcher, "ffprobe"]
    raise ValueError("FFmpeg and FFprobe are required on PATH or through stackplus-media")


def run(command, timeout):
    result = subprocess.run(command, capture_output=True, timeout=timeout, check=False)
    if result.returncode:
        detail = result.stderr.decode(errors="replace").strip().splitlines()
        raise ValueError(f"media tool exited {result.returncode}: {' '.join(detail[-3:])}")
    return result


def probe(ffprobe, video):
    result = run([
        *ffprobe, "-v", "error", *INPUT_OPTIONS, "-i", str(video),
        "-show_entries", "format=duration,start_time:stream=index,codec_type:stream_disposition=attached_pic",
        "-of", "json",
    ], timeout=12)
    metadata = json.loads(result.stdout)
    format_data = metadata.get("format", {})
    try:
        start = Decimal(format_data["start_time"])
        duration = Decimal(format_data["duration"])
    except (InvalidOperation, KeyError, TypeError):
        raise ValueError("input must have a known timeline start and duration") from None
    if not start.is_finite() or not duration.is_finite() or duration <= 0:
        raise ValueError("input must have a finite timeline start and positive duration")
    for stream in metadata.get("streams", []):
        if stream["codec_type"] == "video" and not stream.get("disposition", {}).get("attached_pic"):
            return start, duration, stream["index"]
    raise ValueError("input has no playable video stream")


def frame(ffmpeg, video, stream_index, start, requested):
    result = run([
        *ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "info", *INPUT_OPTIONS,
        "-ss", format(requested, "f"), "-copyts", "-i", str(video),
        "-map", f"0:{stream_index}", "-an", "-sn", "-dn",
        "-vf", f"showinfo,scale=w='min(iw,{MAX_EDGE})':h='min(ih,{MAX_EDGE})':force_original_aspect_ratio=decrease",
        "-frames:v", "1", "-fps_mode", "passthrough", "-c:v", "png", "-f", "image2pipe", "pipe:1",
    ], timeout=20)
    log = result.stderr.decode(errors="replace")
    time_base = TIME_BASE.search(log)
    first = FIRST_FRAME.search(log)
    if not result.stdout.startswith(b"\x89PNG\r\n\x1a\n") or not time_base or not first:
        raise ValueError(f"no frame with a decoded timestamp was found at or after {requested}s")
    pts = int(first[1])
    numerator, denominator = map(int, time_base.groups())
    observed = Decimal(pts) * numerator / denominator - start
    if observed < requested - Decimal("0.000002"):
        raise ValueError(f"decoder returned a frame before the requested {requested}s")
    return result.stdout, {
        "requested_seconds": float(requested),
        "observed_seconds": float(observed),
        "offset_seconds": float(observed - requested),
        "decoder_pts": pts,
        "decoder_time_base": f"{numerator}/{denominator}",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="Authorized local MP4, MOV, MKV, WebM or AVI")
    parser.add_argument("--at", type=time_argument, action="append", required=True,
                        help=f"Local playback time. Repeat for up to {MAX_SAMPLES} distinct times.")
    parser.add_argument("--output", type=Path, required=True, help="New directory for PNGs and receipt")
    args = parser.parse_args()

    try:
        video = args.video.resolve(strict=True)
        if not video.is_file():
            raise ValueError("video must be an existing regular local file")
        if len(args.at) > MAX_SAMPLES or len(args.at) != len(set(args.at)):
            raise ValueError(f"provide at most {MAX_SAMPLES} distinct sample times")
        if args.output.exists() or args.output.is_symlink():
            raise ValueError("output directory already exists")
        if not args.output.parent.is_dir():
            raise ValueError("output directory's parent must exist")
        ffmpeg, ffprobe = installed_tools()
        start, duration, stream_index = probe(ffprobe, video)
        if any(point >= duration for point in args.at):
            raise ValueError(f"sample times must be before the reported container duration of {duration}s")

        saved_frames = []
        samples = []
        for number, point in enumerate(args.at, 1):
            image, data = frame(ffmpeg, video, stream_index, start, point)
            filename = f"frame-{number:02d}.png"
            samples.append({"file": filename, **data})
            saved_frames.append((filename, image))
        receipt = {
            "input": video.name,
            "reported_container_duration_seconds": float(duration),
            "container_start_time_seconds": float(start),
            "stream_index": stream_index,
            "selection": "first frame emitted by each accurate seek, at or after the requested playback time",
            "samples": samples,
        }
        encoded = json.dumps(receipt, indent=2) + "\n"
        args.output.mkdir()
        for filename, image in saved_frames:
            with (args.output / filename).open("xb") as output:
                output.write(image)
        with (args.output / "receipt.json").open("x") as output:
            output.write(encoded)
        sys.stdout.write(encoded)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
