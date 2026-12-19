"""Rebuild the 24 fps picture book from this directory's sibling assets.

Run from regular Python. Only Blender needs bpy and numpy. Use --list to see shots.
"""

import argparse
import json
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

SCRIPTS = Path(__file__).resolve().parent
ASSETS = SCRIPTS.parent / "assets"
FPS = 24


def asset(name):
    return json.loads((ASSETS / name).read_text(encoding="utf-8"))


def timestamp(frame):
    ms = round(1000 * frame / FPS)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}"


def subtitles(cuts):
    offset = cuts[0]["start"]
    n = 0
    for cut in cuts:
        base = cut["start"] - offset
        for cue in cut["cues"]:
            n += 1
            start = timestamp(base + cue["start"])
            stop = timestamp(base + cue["end"])
            yield f"{n}\n{start} --> {stop}\n{cue['text']}\n\n"


def get_blender():
    if os.environ.get("BLENDER"):
        return os.environ["BLENDER"]
    if os.name == "nt" and os.environ.get("ProgramFiles"):
        folder = Path(os.environ["ProgramFiles"])
        installed = folder / "Blender Foundation" / "Blender 5.3" / "blender.exe"
        if installed.is_file():
            return str(installed)
    return "blender"


def encode(ffmpeg, out, stem, count, audio):
    # Read relative paths so "%" in the parent directory cannot alter FFmpeg's image pattern.
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-n",
        "-framerate",
        str(FPS),
        "-start_number",
        "1",
        "-i",
        "frames/%04d.jpg",
    ]
    if audio:
        cmd.extend(
            [
                "-i",
                str(audio),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-af",
                "apad",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
            ]
        )
    cmd.extend(
        [
            "-t",
            f"{count / FPS:.9f}",
            "-vf",
            "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            f"{stem}.mp4",
        ]
    )
    subprocess.run(cmd, cwd=out, check=True)


def main():
    timeline = asset("timeline.json")
    names = [cut["name"] for cut in timeline]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--list", action="store_true", help="List shots, duration in frames and jump heights"
    )
    parser.add_argument("--shot", choices=names + ["all"], default="blossom")
    parser.add_argument("--out", type=Path, default=Path("build"), help="New or empty output directory")
    parser.add_argument("--blender", default=get_blender(), help="Blender 5.3 executable")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="FFmpeg executable with libx264")
    parser.add_argument(
        "--jump-height", type=float, help="Override the jump amplitude in scene units (0 to 1.5)"
    )
    parser.add_argument("--labels", action="store_true", help="Include the illustrated term overlays")
    parser.add_argument("--font", type=Path, help="Burn subtitles with a local CJK font (TTF, TTC, OTF)")
    parser.add_argument(
        "--audio", type=Path, help="Add a local WAV starting at the first selected frame"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--project-only", action="store_true", help="Skip rendering and encoding")
    group.add_argument("--frames-only", action="store_true", help="Render frames but skip encoding")
    args = parser.parse_args()
    jumps = {k: t["jump"][2] for k, t in asset("acting.json").items() if t["jump"]}
    if args.list:
        print("    Shot          Frames  Jump")
        for i, cut in enumerate(timeline, 1):
            print(
                f"{i:02d}  {cut['name']:<12} {cut['end'] - cut['start']:>5}   {jumps.get(cut['name'], '-')}"
            )
        return

    if args.jump_height is not None:
        if args.shot not in jumps and args.shot != "all":
            parser.error("No jump in this shot. Choose all or " + ", ".join(jumps))
        if not (0 <= args.jump_height <= 1.5):
            parser.error("--jump-height must be between 0 and 1.5")
    for path, exts in [(args.audio, (".wav",)), (args.font, (".ttf", ".ttc", ".otf"))]:
        if path and (not path.is_file() or path.suffix.lower() not in exts):
            parser.error(f"Expected a local {'/'.join(exts)} file, got {path}")
    blender = shutil.which(args.blender)
    if not blender:
        parser.error("Set --blender to the Blender 5.3 executable")
    ffmpeg = None
    if not args.project_only and not args.frames_only:
        ffmpeg = shutil.which(args.ffmpeg)
        if not ffmpeg:
            parser.error("Set --ffmpeg or choose --frames-only or --project-only")
        ffmpeg = str(Path(ffmpeg).resolve())

    out = args.out.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error(f"Choose a new or empty directory for --out to keep previous renders intact: {out}")
    out.mkdir(parents=True, exist_ok=True)
    cuts = [dict(cut, index=i) for i, cut in enumerate(timeline) if args.shot in (cut["name"], "all")]
    first, last = cuts[0]["start"], cuts[-1]["end"]
    count = last - first
    (out / f"{args.shot}.srt").write_text("".join(subtitles(cuts)), encoding="utf-8")
    labels = []
    if args.labels:
        (out / "labels").mkdir()
        for item in asset("labels.json"):
            if first <= item["start"] < last:
                path = Path("labels") / Path(item["file"]).name
                shutil.copyfile(ASSETS / path, out / path)
                labels.append(dict(item, file=path.as_posix()))
    if not args.project_only:
        (out / "frames").mkdir()
    settings = dict(
        out=str(out),
        stem=args.shot,
        cuts=cuts,
        labels=labels,
        jump_height=args.jump_height,
        project_only=args.project_only,
        audio=str(args.audio.resolve()) if args.audio else None,
        font=str(args.font.resolve()) if args.font else None,
    )
    with tempfile.TemporaryDirectory(prefix="picturebook-") as folder:
        job = Path(folder) / "job.json"
        job.write_text(json.dumps(settings), encoding="utf-8")
        cmd = [blender, "--background", "--factory-startup", "--app-template", "Storyboarding"]
        if os.name == "nt":
            cmd.extend(["--gpu-backend", "opengl"])
        cmd.extend(["--python-exit-code", "1", "-P", str(SCRIPTS / "blender_render.py"), "--", str(job)])
        subprocess.run(cmd, check=True)
    project = out / f"{args.shot}.blend"
    if not project.stat().st_size:
        raise RuntimeError(f"Empty project: {project}")
    if not args.project_only:
        for n in range(1, count + 1):
            frame = out / "frames" / f"{n:04d}.jpg"
            if not frame.stat().st_size:
                raise RuntimeError(f"Empty frame: {frame}")
    if ffmpeg:
        encode(ffmpeg, out, args.shot, count, args.audio.resolve() if args.audio else None)
    print(f"{args.shot}: {count} frames, {FPS} fps, {count / FPS:.3f} seconds. Output in {out}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(f"{exc.cmd[0]} failed (exit code {exc.returncode}); see its log above.")
