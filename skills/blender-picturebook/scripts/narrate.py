"""Offline Mandarin narration aligned to the 24 fps picture-book timeline.

Run with Python 3.10+ on Windows with a Chinese desktop voice and FFmpeg.
python scripts/narrate.py --out build/narrator.wav
"""

import argparse
from array import array
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave


FPS, RATE = 24, 48_000
SAMPLES_PER_FRAME = RATE // FPS
TIMELINE = Path(__file__).resolve().parents[1] / "assets" / "timeline.json"

# Text and filenames are data on stdin, never interpolated into PowerShell.
# SVSFIsNotXML (16) makes the speech engine treat every line as plain text.
SAPI = r"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$bytes = [Convert]::FromBase64String([Console]::In.ReadToEnd())
$jobs = [Text.Encoding]::UTF8.GetString($bytes) | ConvertFrom-Json
$speaker = New-Object -ComObject SAPI.SpVoice
$voices = @($speaker.GetVoices() | Where-Object {
    $_.GetAttribute('Language') -match '(^|;)0?804(;|$)'
})
if (!$voices.Count) { throw 'NO_MANDARIN_VOICE' }
$speaker.Voice = $voices[0]
foreach ($item in $jobs) {
    $speaker.Rate = $item.rate
    $stream = New-Object -ComObject SAPI.SpFileStream
    $stream.Format.Type = 22
    $stream.Open($item.path, 3, $false)
    try {
        $speaker.AudioOutputStream = $stream
        $null = $speaker.Speak($item.text, 16)
    } finally {
        $stream.Close()
    }
}
"""


def read_timeline():
    cuts = json.loads(TIMELINE.read_text(encoding="utf-8-sig"))
    cues = []
    previous = 0
    for cut in cuts:
        for cue in cut["cues"]:
            start = cut["start"] + cue["start"]
            end = cut["start"] + cue["end"]
            text = cue["text"].strip()
            if not (cut["start"] <= start < end <= cut["end"] and start >= previous and text):
                raise ValueError(f"Check timing or text in {cut['name']}, frame {start}")
            cues.append((start, end, text))
            previous = end
    if not cues:
        raise ValueError("No narration in timeline")
    return cuts[-1]["end"], cues


def record(folder, cues):
    jobs = []
    for i, (start, end, text) in enumerate(cues):
        # Use slightly quicker native speech only for the densest phrases.
        rate = 2 if len(text) * FPS / (end - start) > 5.5 else 1
        jobs.append(dict(path=str(folder / f"{i:03}.wav"), text=text, rate=rate))
    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-EncodedCommand",
            base64.b64encode(SAPI.encode("utf-16-le")).decode("ascii"),
        ],
        input=base64.b64encode(json.dumps(jobs).encode("utf-8")),
        capture_output=True,
    )
    if result.returncode:
        if b"NO_MANDARIN_VOICE" in result.stderr:
            raise RuntimeError("Install a Chinese (Simplified) SAPI desktop voice in Windows.")
        raise RuntimeError("Windows SAPI failed: " + result.stderr.decode(errors="replace")[-900:])
    return [job["path"] for job in jobs]


def trim_padding(audio, rate):
    # Keep onset consonants and phrase tails. Never remove an internal pause.
    i = next((j for j, s in enumerate(audio) if abs(s) > 16), None)
    if i is None:
        raise ValueError("SAPI returned an empty phrase")
    j = len(audio) - next(j for j, s in enumerate(reversed(audio)) if abs(s) > 16)
    return audio[max(0, i - rate // 50) : j + int(rate * 0.055)]


def fit(path, limit, ffmpeg):
    with wave.open(path, "rb") as src:
        if src.getnchannels() != 1 or src.getsampwidth() != 2:
            raise ValueError("Expected mono 16-bit PCM from Windows SAPI")
        rate = src.getframerate()
        raw = array("h", src.readframes(src.getnframes()))
    raw = trim_padding(raw, rate)
    tempo = max(1.0, len(raw) * RATE / (rate * limit))
    for _ in range(3):
        if tempo > 1.30:
            raise ValueError("The text is too long for this cue. Shorten it or extend the shot.")
        # WSOLA preserves pitch. A trailing safety pad protects the last syllable.
        pcm = subprocess.check_output(
            [
                ffmpeg,
                "-v",
                "error",
                "-nostdin",
                "-f",
                "s16le",
                "-ar",
                str(rate),
                "-ac",
                "1",
                "-i",
                "pipe:0",
                "-af",
                f"apad=pad_dur=0.12,atempo={tempo:.7f}",
                "-ar",
                str(RATE),
                "-ac",
                "1",
                "-f",
                "s16le",
                "pipe:1",
            ],
            input=raw.tobytes(),
        )
        speech = trim_padding(array("h", pcm), RATE)
        if len(speech) <= limit:
            return speech, tempo
        tempo *= len(speech) / limit * 1.008
    raise ValueError("Cannot fit the complete phrase. Increase the cue duration.")


def build(out, ffmpeg):
    frames, cues = read_timeline()
    bus = array("h", [0]) * (frames * SAMPLES_PER_FRAME)
    with tempfile.TemporaryDirectory(prefix="picturebook-voice-") as tmp:
        paths = record(Path(tmp), cues)
        for i, (path, (start, end, text)) in enumerate(zip(paths, cues), 1):
            offset = start * SAMPLES_PER_FRAME
            limit = (end - start) * SAMPLES_PER_FRAME
            try:
                line, tempo = fit(path, limit, ffmpeg)
            except ValueError as exc:
                raise ValueError(f"Cue {i}, frames {start}..{end}: {exc}") from exc
            bus[offset : offset + len(line)] = line
            print(f"{i:02} {start}..{end}  {len(line) / RATE:.3f}/{limit / RATE:.3f}s  {tempo:.3f}x")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("xb") as dest, wave.open(dest, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(bus.tobytes())
    print(f"{len(cues)} cues, {len(bus)} mono samples at {RATE} Hz, {frames / FPS:.3f}s: {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    if args.out.suffix.lower() != ".wav" or args.out.exists():
        parser.error("--out must name a new WAV file")
    if not shutil.which("powershell.exe"):
        parser.error("Windows PowerShell and a local Chinese SAPI voice are required")
    ffmpeg_path = shutil.which(args.ffmpeg)
    if not ffmpeg_path:
        parser.error("Add FFmpeg to PATH or pass --ffmpeg")
    try:
        build(args.out.resolve(), ffmpeg_path)
    except (OSError, ValueError, RuntimeError, wave.Error, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
