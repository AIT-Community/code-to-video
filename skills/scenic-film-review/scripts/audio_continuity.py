"""Detect missing sound on the video timeline with FFmpeg's silence filter."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess

EVENT = re.compile(r"silence_(start|end):\s*(-?\d+(?:\.\d+)?(?:e[+-]?\d+)?)")

def video_origin(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=start_time", "-of", "json", str(path),
    ])
    stream, = json.loads(result)["streams"]
    return float(stream.get("start_time", 0))


def silence_intervals(path, duration, min_gap=.25, threshold=-48, *, start_time=None):
    if not all(map(math.isfinite, (duration, min_gap, threshold))) or duration <= 0 or min_gap <= 0 or threshold >= 0:
        raise ValueError("Invalid audio continuity parameters")
    start_time = video_origin(path) if start_time is None else float(start_time)
    if not math.isfinite(start_time):
        raise ValueError("Invalid video start time")
    # Align to the first video frame before filling missing audio at either end.
    filters = (f"asetpts=PTS-({start_time:.9f})/TB,aresample=48000:async=1:first_pts=0,apad=whole_dur={duration:.9f},"
               f"atrim=end={duration:.9f},silencedetect=n={threshold}dB:d={min_gap}")
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-v", "info", "-nostats", "-xerror", "-copyts",
         "-i", str(path), "-map", "0:a:0", "-af", filters, "-f", "null", "-"],
        capture_output=True, check=True, text=True, encoding="utf-8", errors="replace"
    )
    intervals = []
    start = None
    for kind, value in EVENT.findall(result.stderr):
        timestamp = min(duration, max(0.0, float(value)))
        if kind == "start":
            start = timestamp
        elif start is not None:
            intervals.append((start, timestamp))
            start = None
    if start is not None:
        intervals.append((start, duration))
    return intervals

def require_audio_continuity(path, duration, min_gap=.25, threshold=-48, *, start_time=None):
    intervals = silence_intervals(path, duration, min_gap, threshold, start_time=start_time)
    if intervals:
        windows = ", ".join(f"{start:.3f}–{end:.3f} s" for start, end in intervals)
        raise ValueError(f"Audio gap below {threshold} dBFS ({min_gap:g} s): {windows}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--duration", required=True, type=float)
    parser.add_argument("--min-gap", default=.25, type=float)
    args = parser.parse_args()
    try:
        require_audio_continuity(args.file, args.duration, args.min_gap)
    except (ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error

if __name__ == "__main__":
    main()
