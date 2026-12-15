"""只读比较同类材质或已配准的 A/B 画面。需 NumPy 和 FFmpeg，按 SDR 显示像素计算。"""

import argparse
import json
import pathlib
import subprocess
import sys
import numpy as np


def read(path, at, width, height):
    if min(width, height) < 16 or at < 0:
        raise ValueError("检查尺寸过小或时间为负")
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-ss",
        str(at),
        "-frames:v",
        "1",
        "-vf",
        f"scale={width}:{height}:flags=area",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    data = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    if len(data) != width * height * 3:
        raise ValueError("没有取得完整图像，检查文件和时间位置")
    return (
        np.frombuffer(data, dtype=np.uint8).reshape(height, width, 3).astype(np.float32)
    )


def region(rect, w, h):
    x, y, u, v = rect
    if not (0 <= x < u <= 1 and 0 <= y < v <= 1):
        raise ValueError("区域按 x0 y0 x1 y1 提供，左上为 0 0，右下为 1 1")
    return np.s_[int(y * h) : int(np.ceil(v * h)), int(x * w) : int(np.ceil(u * w))]


def stats(rgb):
    # Y' 近似表示 SDR 显示亮度，无法求出现场照度。
    a = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    p = np.percentile(a, [5, 25, 50, 75, 95])
    return {
        "pixels": int(a.size),
        "Yp05_25_50_75_95": p.round(2).tolist(),
        "RGBmean": np.mean(rgb, axis=(0, 1), dtype=np.float64).round(2).tolist(),
        "all_channels_ge250_pct": round(100 * float((rgb.min(-1) >= 250).mean()), 3),
        "all_channels_le5_pct": round(100 * float((rgb.max(-1) <= 5).mean()), 3),
        "contrast_P95_P05": round(float(p[-1] - p[0]), 2),
    }


def report(a, b, roi_a, roi_b, ab):
    h, w = a.shape[:2]
    u = region(roi_a, w, h)
    v = region(roi_b, w, h)
    out = dict(ref=stats(a[u]), candidate=stats(b[v]))
    if ab:
        if roi_a != roi_b:
            raise ValueError("局部 A/B 需要相同坐标")
        mask = np.zeros((h, w), bool)
        mask[u] = True
        diff = np.abs(a - b).mean(-1)
        out["registered_only"] = {
            "mean_diff_inside": round(float(diff[mask].mean()), 3)
        }
        if (~mask).any():
            out["registered_only"].update(
                mean_diff_outside=round(float(diff[~mask].mean()), 3),
                outside_pixels_over_8_pct=round(
                    100 * float((diff[~mask] > 8).mean()), 3
                ),
            )
    out["scope"] = (
        "同类区域的显示亮度与颜色。不同构图请分别标框。差分只检查同帧改动是否外溢，不能评价真实感。"
    )
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reference", type=pathlib.Path)
    cli.add_argument("candidate", type=pathlib.Path)
    cli.add_argument("--seconds", type=float, nargs=2, default=[0, 0])
    cli.add_argument("--roi", type=float, nargs=4, default=[0, 0, 1, 1])
    cli.add_argument("--candidate-roi", type=float, nargs=4)
    cli.add_argument("--size", type=int, nargs=2, default=[960, 540])
    cli.add_argument("--ab", action="store_true")
    opt = cli.parse_args()
    try:
        arr = [
            read(p, t, *opt.size)
            for p, t in zip([opt.reference, opt.candidate], opt.seconds)
        ]
        print(
            json.dumps(
                report(*arr, opt.roi, opt.candidate_roi or opt.roi, opt.ab),
                indent=2,
                ensure_ascii=False,
                allow_nan=False,
            )
        )
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
