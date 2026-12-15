"""BOP! 高潮前后八拍。用 Python 标准库计算动作参数，不依赖渲染器。"""

from math import cos, exp, pi, sin, tau

BPM = 128
FPS = 60
RATE = 48_000


def ramp(t, start, end):
    x = max(0.0, min(1.0, (t - start) / (end - start)))
    return x * x * (3 - 2 * x)


def bounce(t):
    """一拍一次的抛物线。整数拍触地，半拍处达到单位高度。"""
    p = t % 1
    return 4 * p * (1 - p)


def pulse(t, decay=6):
    p = t % 1
    return min(1.0, exp(-decay * p) + ramp(p, 0.86, 1.0))


def dip(b):
    """取自配乐的停顿包络，只表示这条曲线对音乐总线的乘数。"""
    points = [(28, 1), (30.87, 1), (31, 0.018), (31.41, 0.018), (31.5, 0.91), (32, 1)]
    for (start, a), (end, z) in zip(points, points[1:]):
        if b < end:
            return a + (z - a) * (b - start) / (end - start)
    return 1.0


def shot(b):
    """按绝对拍数取样，起点为 0 拍。角度用弧度，位置用场景单位。"""
    if not 28 <= b < 36:
        raise ValueError("示例范围为 28 ≤ b < 36")

    seconds = b * 60 / BPM
    timing = {
        "beat": b,
        "seconds": seconds,
        "nearest_frame": round(b * (FPS * 60 / BPM)),
        "sample": round(b * (RATE * 60 / BPM)),
        "dip": dip(b),
    }
    if b < 32:
        # 圆阵转到第 31 拍停住。半拍后只让笑脸和相机继续运动。
        f = min(b - 28, 3.0)
        q = ramp(b, 31.5, 32)
        return {
            **timing,
            "scene": "orbit",
            "angles": [i * tau / 7 + 0.35 * f + 0.132 * f**2 for i in range(7)],
            "radius": 3.27 - 0.71 * f / 3,
            "smile_roll": 1.9 * f + 1.38 * q,
            "camera_z": 12.52 - 3.24 * f / 3 - 5.31 * q,
            "camera_roll": 0.38 - 0.84 * f / 3 + 0.61 * q,
        }

    # 主罐的跳高以局部坐标表示。两侧罐的纵向位置还叠加了一次入场大弧线。
    t = b - 32
    u = min(1.0, t / 1.92)
    scale_y = 1 - 0.052 * pulse(t, 11) + 0.019 * sin(tau * t)
    return {
        **timing,
        "scene": "drop",
        "hero_lift": (0.6 + 0.61 * max(0, 1 - t)) * bounce(t),
        "hero_scale": (scale_y**-0.5, scale_y, scale_y**-0.5),
        "hero_turn": 0.24 * cos(pi * t) + pi * ramp(t, 2, 3),
        "speaker": pulse(t - 0.04),
        "side_y": 3.24 + 0.361 * bounce(t - 0.187) + 0.876 * 4 * u * (1 - u),
        "camera_z": 11.23 - 1.42 * pulse(t, 8) + 1.26 * ramp(t, 0, 1.6),
    }


def at_frame(frame, fps=FPS):
    return shot(frame * BPM / (fps * 60))


if __name__ == "__main__":
    print("拍数     秒数      最近帧   采样点    停顿增益  镜头参数")
    for beat in (28, 30, 31, 31.25, 31.5, 31.75, 32, 32.04, 32.187, 32.5, 33, 35.5):
        s = shot(beat)
        if s["scene"] == "orbit":
            detail = f"首罐角度 {s['angles'][0]:.3f}  相机 Z {s['camera_z']:.3f}"
        else:
            detail = f"主罐跳高 {s['hero_lift']:.3f}  振膜 {s['speaker']:.3f}"
        print(
            f"{beat:6.3f}  {s['seconds']:7.4f}  {s['nearest_frame']:5}   "
            f"{s['sample']:7}    {s['dip']:.3f}   {detail}"
        )
