"""Mix a licensed local track under a clean narration file. Requires FFmpeg + ffprobe."""

import argparse
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import wave


def duration(path):
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a:0",
                "-show_entries",
                "stream=duration:format=duration",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    if not data.get("streams"):
        raise ValueError(f"No audio stream in {path.name}")
    return float(data["streams"][0].get("duration", data["format"].get("duration")))


def loudness(path, start, span):
    p = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostdin",
            "-nostats",
            "-ss",
            str(start),
            "-t",
            str(span),
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-af",
            "aresample=48000,aformat=channel_layouts=stereo,ebur128",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
    )
    levels = re.findall(rb"I:\s+(-?[\d.]+) LUFS", p.stderr)
    if not levels or float(levels[-1]) < -65:
        raise ValueError(f"No measurable audio in {path.name}")
    return float(levels[-1])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--voice", type=Path, required=True, help="Narration without a previous music bed")
    p.add_argument("--music", type=Path, required=True, help="Local recording cleared for this use")
    p.add_argument("--start", type=float, default=0, help="Music in-point in seconds")
    p.add_argument("--level", type=float, default=-22.5, help="Track LUFS before voice ducking")
    p.add_argument("--credit", required=True, help="Track title and artist")
    p.add_argument("--source", required=True, help="Page identifying the track")
    p.add_argument("--license-url", required=True, help="License checked for the intended use")
    p.add_argument("--out", type=Path, required=True, help="Fresh mixed .wav file")
    a = p.parse_args()
    details = a.out.with_suffix(".music.json")
    if a.out.suffix.lower() != ".wav" or a.out.exists() or details.exists():
        p.error("Provide a new .wav path without an existing .music.json record.")
    if not math.isfinite(a.start) or a.start < 0 or not -45 <= a.level <= -10:
        p.error("Invalid music start or level.")
    if not a.voice.is_file() or not a.music.is_file() or a.music.resolve() == a.voice.resolve():
        p.error("Two different local audio files are required.")
    span = duration(a.voice)
    if not math.isfinite(span) or span <= 0.5 or duration(a.music) + 0.001 < a.start + span:
        p.error(
            "The selected music does not cover the whole narration. Choose another in-point or track."
        )
    voice_gain = -16.4 - loudness(a.voice, 0, span)
    music_gain = a.level - loudness(a.music, a.start, span)
    fade = min(1.6, span / 4)
    n = round(48000 * span)
    same = f"aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=end_sample={n},asetpts=N/SR/TB"
    filters = (
        f"[0:a:0]{same},volume={voice_gain:.3f}dB,asplit=2[vo][control];"
        f"[1:a:0]{same},volume={music_gain:.3f}dB,afade=t=in:d=0.25,"
        f"afade=t=out:st={span - fade:.8f}:d={fade}[bed];"
        "[bed][control]sidechaincompress=threshold=0.057:ratio=2.0:attack=18:release=440:makeup=1[duck];"
        "[vo][duck]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.80:level=0:latency=1[out]"
    )
    a.out.parent.mkdir(exist_ok=True, parents=True)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-n",
            "-i",
            str(a.voice),
            "-ss",
            str(a.start),
            "-t",
            str(span + 0.05),
            "-i",
            str(a.music),
            "-filter_complex",
            filters,
            "-map",
            "[out]",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(a.out),
        ],
        check=True,
    )
    with wave.open(str(a.out), "rb") as wav:
        if abs(wav.getnframes() - n) > 1:
            raise ValueError("Unexpected output length. Check the source timestamps.")
    receipt = {
        "mixed_on": date.today().isoformat(),
        "credit": a.credit,
        "source": a.source,
        "license": a.license_url,
        "music_sha256": hashlib.sha256(a.music.read_bytes()).hexdigest(),
        "start_s": a.start,
        "end_s": round(a.start + span, 6),
        "duration_s": span,
        "target_music_lufs": a.level,
        "mixed_lufs": loudness(a.out, 0, span),
        "treatment": "original speed, fades, ducking under narration",
    }
    details.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(f"{a.out} / {span:.3f} s / {receipt['mixed_lufs']} LUFS / {details.name}")


if __name__ == "__main__":
    main()
