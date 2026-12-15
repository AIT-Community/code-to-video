"""逐帧读取时间戳和灰度缩略图，定位跳帧或重复画面。需 NumPy、FFmpeg 和 ffprobe。"""

import argparse
import json
import subprocess as sp
from pathlib import Path
import numpy as np


def probe(path):
    opts = ["ffprobe", "-v", "error", "-of", "json"]
    streams = json.loads(
        sp.check_output(
            opts
            + [
                "-show_entries",
                "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,duration,sample_rate,channels",
                path,
            ]
        )
    )["streams"]
    raw = json.loads(
        sp.check_output(
            opts
            + [
                "-select_streams",
                "v:0",
                "-show_frames",
                "-show_entries",
                "frame=best_effort_timestamp_time",
                path,
            ]
        )
    )
    stamps = np.asarray([float(f["best_effort_timestamp_time"]) for f in raw["frames"]])
    if len(stamps) < 2:
        raise ValueError("至少需要两帧画面")
    delta = np.diff(stamps)
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-threads",
        "3",
        "-i",
        path,
        "-an",
        "-map",
        "0:v:0",
        "-vf",
        "scale=240:136:flags=area,format=gray",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-",
    ]
    frames = []
    values = []
    last = None
    with sp.Popen(cmd, stdout=sp.PIPE) as p:
        while True:
            data = p.stdout.read(240 * 136)
            if not data:
                break
            frame = np.frombuffer(data, dtype=np.uint8).astype(np.float32)
            if frame.size != 240 * 136:
                raise RuntimeError("解码帧不完整")
            if last is not None:
                values.append(float(np.abs(frame - last).mean()))
            frames.append(float(np.mean(frame)))
            last = frame
        if p.wait():
            raise RuntimeError("视频解码失败")
    if len(stamps) != len(frames):
        raise ValueError("时间戳数与解码帧数不一致")
    d = np.asarray(values)

    def times(mask):
        return [round(float(t), 5) for t in stamps[1:][mask][:40]]

    return dict(
        streams=streams,
        decoded=len(frames),
        adjacent=len(values),
        dt_min_med_max=np.percentile(delta, [0, 50, 100]).round(7).tolist(),
        nonmonotonic_at=times(delta <= 0),
        long_gaps_at=times(delta > 1.6 * np.median(delta)),
        luma_min_max=[round(min(frames), 2), round(max(frames), 2)],
        identical_thumbnails=int((d == 0).sum()),
        identical_at=times(d == 0),
        slow_at=times(d < 0.09),
        mad_min_med_max=np.percentile(d, [0, 50, 100]).round(4).tolist(),
        largest_changes=[
            (round(float(stamps[i + 1]), 4), round(float(d[i]), 3))
            for i in np.argsort(d)[-6:][::-1]
        ],
        scope="按 240×136 灰度缩略图统计，时间单位为秒。回到原片区分剪点、闪光、停镜和异常。",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("film", type=Path)
    print(
        json.dumps(
            probe(str(parser.parse_args().film.resolve(strict=True))),
            ensure_ascii=False,
            indent=2,
        )
    )
