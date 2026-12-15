"""根据两组正交水平方向的线段估算灭点和视场角。输入为 UTF-8 JSON，坐标以左上为原点，向下为正。"""

import argparse
import json
import math
import pathlib
import random
import sys


def vanishing(lines):
    if len(lines) < 2:
        raise ValueError("每组至少两条直线")
    aa = bb = ab = ac = bc = 0.0
    rays = []
    for x, y, u, v in lines:
        length = math.hypot(x - u, y - v)
        if length < 1:
            raise ValueError("线段过短或端点重复")
        a, b = (y - v) / length, (u - x) / length
        c = -a * x - b * y
        aa += a * a
        bb += b * b
        ab += a * b
        ac += a * c
        bc += b * c
        rays.append((a, b, c))
    det = aa * bb - ab * ab
    if det < 1e-10 * len(lines) ** 2:
        raise ValueError("同组直线几乎平行，无法稳定定位灭点")
    x, y = (ab * bc - bb * ac) / det, (ab * ac - aa * bc) / det
    err = math.sqrt(sum((x * a + y * b + c) ** 2 for a, b, c in rays) / len(rays))
    span = math.degrees(
        math.asin(
            min(1.0, max(abs(a * e - b * d) for a, b, _ in rays for d, e, _ in rays))
        )
    )
    return x, y, err, span


def estimate(w, h, pp, l1, l2):
    u, v, err1, span1 = vanishing(l1)
    r, s, err2, span2 = vanishing(l2)
    cx, cy = pp
    f2 = -((u - cx) * (r - cx) + (v - cy) * (s - cy))
    if f2 <= 0 or not math.isfinite(f2):
        raise ValueError("无法获得正焦距。检查方向是否正交、有无裁切、主点和标注")
    f = math.sqrt(f2)
    horizon = None if abs(r - u) < 1.0e-7 else v + (cx - u) * (s - v) / (r - u)
    return dict(
        vanishing_px=[[u, v], [r, s]],
        focal_px=f,
        vertical_fov_deg=math.degrees(2 * math.atan(0.5 * h / f)),
        horizontal_fov_deg=math.degrees(2 * math.atan(0.5 * w / f)),
        horizon_y_at_cx=horizon,
        fit_rms_px=[err1, err2],
        angular_spread_deg=[span1, span2],
        centered=abs(cx - w / 2) < 1e-6 and abs(cy - h / 2) < 1e-6,
    )


def evaluate(d, uncertainty):
    w, h = d["size"]
    if min(w, h) <= 0 or uncertainty < 0:
        raise ValueError("宽、高须为正，误差须非负")
    pp = d.get("principal", [w / 2, h / 2])
    a, b = d["axis_a"], d["axis_b"]
    out = estimate(w, h, pp, a, b)
    rnd = random.Random(7)

    def varied(lines):
        return [
            [x + rnd.uniform(-uncertainty, uncertainty) for x in line] for line in lines
        ]

    results = []
    for _ in range(300):
        try:
            results.append(estimate(w, h, pp, varied(a), varied(b))["vertical_fov_deg"])
        except ValueError:
            pass
    results.sort()
    out["sensitivity"] = {
        "tested": 300,
        "usable": len(results),
        "jitter_px": uncertainty,
        "p10_p90_deg": [results[int((len(results) - 1) * p)] for p in (0.1, 0.9)]
        if results
        else None,
    }
    out["limits"] = (
        "近似初值。假定两组为正交水平轴，等像素，已去畸变。单图不推断米制尺度。偏心主点需要非对称投影。"
    )
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=pathlib.Path)
    cli.add_argument("--jitter", type=float, default=1.0)
    args = cli.parse_args()
    try:
        x = json.loads(args.data.read_text(encoding="utf-8-sig"))
        print(
            json.dumps(
                evaluate(x, args.jitter), indent=2, ensure_ascii=False, allow_nan=False
            )
        )
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(str(exc))
