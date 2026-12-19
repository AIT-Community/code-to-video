"""小兔的逐帧表演。

从 assets/acting.json 取出一镜的动作。先定手心接住花、叶、雪的位置，
再逐帧处理身体和耳朵，最后把每根线条写入该帧自己的 Grease Pencil 图画。
坐标平面是 XZ，朝右为 +X，朝上为 +Z。
"""

import numpy as np
from pathlib import Path
import json
import math
from math import sin, cos, pi, radians, tau
from functools import lru_cache


def sat(u):
    return min(1, max(0, u))


def ease(u):
    u = sat(u)
    return u * u * (3 - 2 * u)


def ramp(a, b, t):
    return ease((t - a) / (b - a))


def curve(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (u, a), (v, b) in zip(keys, keys[1:]):
        if t <= v:
            return a + (b - a) * ramp(u, v, t)
    return keys[-1][-1]


def pulse(t, c, width):
    return math.exp(-(((t - c) / width) ** 2))


def win(t, start, stop, k=0.066):
    return ramp(start - k, start, t) * (1 - ramp(stop, stop + k, t))


# pitch、yaw 管抬头和转脸，right 管伸出的手臂与水平线的角度（度），left 管另一只手的幅度。
# smiles 是笑容的时间段，blinks 是每次眨眼的中心时刻，时间都按单镜长度归一化。

takes = json.loads(
    (Path(__file__).resolve().parent.parent / "assets" / "acting.json").read_text(encoding="utf8")
)


@lru_cache(None)
def unit(n):
    return [(cos(tau * j / n), sin(tau * j / n)) for j in range(n)]


def ellipse(x, z, w, h, a=0, n=22):
    c, s = cos(a), sin(a)
    return [(x + c * w * u - s * h * v, z + s * w * u + c * h * v) for u, v in unit(n)]


def write_ink(layer, frame, paths):
    # 创建图层时已经留出第 1 帧，后续每帧新建图画，才能在 Blender 中逐张修改。
    d = (layer.frames[0] if frame == 1 else layer.frames.new(frame)).drawing
    d.add_strokes([len(p[0]) for p in paths])

    # Bulk-writes keep several million control points interactive in the native file.
    def attr(key, kind, domain, vals, dtype):
        a = d.attributes.get(key) or d.attributes.new(key, kind, domain)
        a.data.foreach_set(
            "vector" if kind == "FLOAT_VECTOR" else "value", np.asarray(vals, dtype=dtype).ravel()
        )

    attr(
        "position",
        "FLOAT_VECTOR",
        "POINT",
        [(x, 0, z) for p, m, r, cy in paths for x, z in p],
        np.float32,
    )
    attr(
        "radius",
        "FLOAT",
        "POINT",
        [r * (1 + 0.075 * sin(j * 0.61)) for p, m, r, cy in paths for j in range(len(p))],
        np.float32,
    )
    attr("opacity", "FLOAT", "POINT", np.ones(sum(len(p[0]) for p in paths)), np.float32)
    attr("material_index", "INT", "CURVE", [q[1] for q in paths], np.int32)
    attr("cyclic", "BOOLEAN", "CURVE", [q[3] for q in paths], np.bool_)
    attr("fill_id", "INT", "CURVE", [idx + 1 if q[3] else 0 for idx, q in enumerate(paths)], np.int32)
    d.tag_positions_changed()


def hare(x, y, s=1, *, hat=False):
    from picturebook import (
        Art,
        shadow,
        mix,
        ink,
        ivory,
        scarlet,
        B,
        N,
        name,
        smooth,
        obj,
        move,
        size,
        col,
        jump_height,
    )

    if name == "bug":
        y += 0.09
        s *= 0.93
    if name == "wheat":
        x -= 0.24
        y += 0.095
    if name == "bud":
        x += 0.18
        s *= 0.94
    if name == "wonder":
        s *= 0.985
    if name in ("snow", "maple", "blossom"):
        x -= 0.16
    track = takes[name]
    aim, turn, right, left, smiles, blinks, jump = (
        track[k] for k in ("pitch", "yaw", "right", "left", "smiles", "blinks", "jump")
    )
    # 改跳高只换第三项。起跳时刻、腾空帧数和水平位移都保持原值。
    if jump and jump_height is not None:
        jump = (*jump[:2], jump_height, jump[3])
    a = Art()
    a.oval(0, 0, 0.019, 0.54, 0.193, shadow, n=30, ground=True)
    a.oval(0.035, 0, 0.023, 0.359, 0.112, mix(shadow, ink, 0.16), ground=True)
    spot = a.bake("Soft contact | " + name, (x, y, 0.112 if name == "heat" else 0))
    gp = B.grease_pencils.new("Yue | " + name)
    ob = obj("Yue | " + name, gp, (x, y, 0.023 if name != "heat" else 0.144))
    gp.layers.new("Acting | 24 fps").frames.new(1)
    gp = ob.data
    gp.stroke_depth_order = "2D"
    ob.rotation_euler = (0, 0, 0)
    ob.scale = (s, s, s)
    ob["Exposure"] = "24 unique drawings per second"
    ob["Acting"] = name
    layer = gp.layers[0]
    layer.use_lights = False
    cache = {}
    phase = 0.34 * len(name)

    def paint(f, probe=False):
        # Blender 从 1 数到 N，动作曲线从 0 走到 1。
        u = (f - 1) / (N - 1)
        dt = 1 / (N - 1)
        paths = []

        def shape(p, fill=None, line=ink, r=0.013, closed=True):
            tag = (fill, line)
            if tag not in cache:
                title = "Yue | " + (fill or "none") + " / " + (line or "none")
                mat = B.materials.get(title)
                if not mat:
                    mat = B.materials.new(title)
                    B.materials.create_gpencil_data(mat)
                    sty = mat.grease_pencil
                    sty.show_fill = bool(fill)
                    sty.show_stroke = bool(line)
                    sty.color = col(line) if line else (0, 0, 0, 0)
                    if fill:
                        sty.fill_color = col(fill)
                cache[tag] = len(gp.materials)
                gp.materials.append(mat)
            paths.append((p, cache[tag], r if line else 0.0001, closed))

        def line(p, c=ink, r=0.011):
            shape(smooth(p, 2, False), None, c, r, False)

        def disk(dx, dz, w, h, c, an=0, n=16):
            shape(ellipse(dx, dz, w, h, an, n), c, None)

        pre = air = fall = lift = land = after = jumpX = 0
        launch = 0
        if jump:
            start, ticks, height, distance = jump
            # k 从起跳那一刻开始计帧。负值用于预蹲，超过 ticks 后进入落地缓冲。
            k = (u - start) * (N - 1)
            p = sat(k / ticks)
            pre = ramp(-10, -4, k) * (1 - ramp(-4, 0, k))
            launch = pulse(k, 0.7, 2)
            land = pulse(k - ticks, 2, 2.28)
            after = pulse(k - ticks, 6.7, 2.8)
            air = sin(pi * p)
            fall = sin(2 * pi * p)
            # p 从 0 走到 1。抛物线两端都落回地面，半程处达到设定高度。
            lift = height * 4 * p * (1 - p)
            jumpX = distance * (p - 0.37)
        move(spot, f, x + jumpX * s, y, 0.112 if name == "heat" else 0)
        size(spot, f, (s * (1 - 0.34 * air), s * (1 - 0.35 * air), 1))
        gl = curve(u + 2 * dt, aim)  # 视线比抬头先到两帧。
        pitch = curve(u, aim)
        yaw = curve(u, turn)
        speed = curve(u, aim) - curve(u - 4 * dt, aim)
        dr = curve(u, turn) - curve(u - 3 * dt, turn)
        breath = sin(0.116 * f + phase)
        wave = sin(0.193 * f + phase)
        wind = sin(0.145 * f + 2.3 * phase) + 0.38 * sin(0.31 * f + 0.7)
        crouch = pre * 0.174 + land * 0.198 - after * 0.055 - launch * 0.063
        if name == "bug":
            crouch += 0.198 * win(u, 0.37, 0.63, 0.17)
        if name in ["pole", "long", "short", "lamp"]:
            crouch += 0.055 * max(0, -pitch)
        if name == "rain":
            crouch += 0.079 * pulse(u, 0.396, 0.053)
        if name == "outro":
            crouch += 0.07 * pulse(u, 0.845, 0.06)
        if name == "snow":
            crouch += 0.07 * pulse(u, 0.85, 0.083)
        nod = sum(0.043 * pulse(u, t + 0.045, 0.046) for t in blinks)
        tilt = (
            0.24 * pitch
            + 0.048 * speed
            + 0.042 * air
            - 0.062 * pre
            - 0.108 * land
            + 0.019 * breath
            - 0.26 * nod
        )
        look = 1 + yaw
        drop = 0.5 * nod + 0.043 * max(0, -pitch)
        dx = jumpX
        lean = -0.076 * pitch - 0.03 * pre + 0.077 * air + 0.069 * land + 0.026 * dr + 0.012 * wave
        if name == "bug":
            lean += 0.145 * win(u, 0.34, 0.60, 0.16)
        if name == "wheat":
            lean += 0.046 * win(u, 0.65, 0.8)
        bend = 1 - crouch * 1.46 + 0.018 * breath
        width = 1 + 0.56 * crouch - 0.062 * air

        def body(px, pz):
            return (dx + px * width + lean * (pz - 0.12) * 1.28, lift + 0.126 + (pz - 0.126) * bend)

        def bp(points):
            return [body(*q) for q in points]

        nx, nz = body(0, 0.735)
        # neck, body and face have different degrees of rotation and inertia
        hx = nx + 0.027 * look + 0.44 * lean
        hz = nz + 0.335 - drop + 0.013 * breath + 0.019 * fall
        c = cos(tilt)
        sn = sin(tilt)

        def hp(p):
            return [(hx + c * a - sn * (b - 1.054), hz + sn * a + c * (b - 1.054)) for a, b in p]

        def hdot(x0, z0, w, h, k, ang=0):
            shape(hp(ellipse(x0, z0, w, h, ang, 16)), k, None)

        def hl(p, color=ink, r=0.01):
            line(hp(p), color, r)

        def wink(a):
            h = f - a * (N - 1)
            return ramp(-2.4, 0.25, h) * (1 - ramp(1.3, 4.1, h))

        eyes = max([wink(b) for b in blinks] + [0])
        joy = max([win(u, a, b, 0.042) for a, b in smiles] + [0])
        joyeyes = (
            joy
            if name
            in ["blossom", "equal", "equal2", "outro", "maple", "bud", "snow", "heat", "long", "short"]
            else 0.04
        )
        eyes = max(eyes, joyeyes, land * 0.97)

        # Scarf's two tails travel with different phase and intermediate bends, rooted at the knot.
        def tail(v, second=False):
            offset = 0.08 if second else 0
            angle = (
                0.11
                + (wind * 0.15 - 0.098) * v
                - 0.16 * sin(6.6 * v - f * 0.22 + offset)
                + 0.52 * fall * v
                - 0.12 * land
                + offset
            )
            windx = nx - 0.225 - (0.694 if not second else 0.505) * v * (1 + 0.06 * wave)
            windz = max(0.125 + lift, nz - 0.016 - v * (angle * 0.82 + (0.22 if second else 0.047)))
            return windx, windz

        for other in [True, False]:
            L = []
            U = []
            for j in range(19):
                v = j / 18
                xx, zz = tail(v, other)
                r = 0.071 + 0.029 * v - 0.026 * sin(pi * v)
                L.append((xx, zz - r))
                U.append((xx, zz + r))
            shape(U + [(xx + 0.071, zz)] + L[::-1], "993734" if other else "dd4933", ink, 0.011)
            k = tail(0.77, other)
            line([(k[0], k[1] - 0.062), (k[0] - 0.025, k[1] + 0.062)], "f6b255", 0.012)
        # Cotton tail and staggered airborne paws. On the ground, each sole stays locked in place.
        tx, tz = body(-0.352, 0.357)
        tz += 0.019 * wave + 0.044 * air - 0.041 * land
        shape(ellipse(tx, tz, 0.149, 0.139), ivory)
        disk(tx - 0.035, tz + 0.027, 0.086, 0.083, "fffef6")
        for foot in [-1, 1]:
            pz = 0.092 + lift + air * (0.067 + foot * 0.029) + foot * 0.021 * fall
            px = dx + foot * (0.184 + 0.077 * air) + 0.062 * air
            an = air * (0.47 * foot - 0.29) + 0.16 * fall
            hip = body(0.166 * foot, 0.224)
            shape(
                smooth(
                    [
                        (hip[0] - 0.067, hip[1]),
                        (hip[0] + 0.071, hip[1]),
                        (px + 0.07, pz),
                        (px - 0.061, pz),
                    ]
                ),
                ivory,
            )
            shape(ellipse(px, pz, 0.176 + 0.033 * (land + pre), 0.085, an, 24), "fbe5ba")
            disk(px + 0.006, pz + 0.018, 0.146, 0.058, ivory, an)
            line([(px + 0.091, pz + 0.031), (px + 0.104, pz + 0.005)], "bb8464", 0.006)
        # Arm shape follows an unequal two-section arc. Shoulder and forepaw remain attached.
        ra = radians(curve(u, right) + 2.7 * breath + 6.2 * fall)
        la = curve(u, left)
        if name == "outro":
            ra += win(u, 0.31, 0.73, 0.085) * radians(25) * sin(31 * u + 1.1)
        if name == "rain":
            ra += 0.094 * sin(f * 0.55) * win(u, 0.18, 0.35)
        if name == "heat":
            ra += 0.21 * sin(0.42 * f) * win(u, 0.15, 0.55)
        if name in ["equal", "equal2"]:
            ra += 0.044 * sin(f * 0.18)
        shoulder = body(0.227, 0.575)

        def limb(p, theta, length, colr, side=1):
            c0 = cos(theta) * side
            s0 = sin(theta)

            def local(v, w):
                return (p[0] + c0 * v - s0 * w * side, p[1] + s0 * v + c0 * w * side)

            shape(
                smooth(
                    [
                        local(-0.071, 0),
                        local(0.014, 0.097),
                        local(0.145, 0.082),
                        local(length - 0.015, 0.093),
                        local(length + 0.073, 0.04),
                        local(length + 0.067, -0.054),
                        local(length - 0.015, -0.104),
                        local(0.104, -0.096),
                        local(-0.03, -0.082),
                    ],
                    2,
                ),
                colr,
                ink,
                0.0125,
            )
            line([local(length + 0.045, 0.012), local(length + 0.015, -0.007)], "bd8766", 0.006)
            return local(length + 0.03, 0)

        hand = limb(shoulder, ra, 0.338 + 0.037 * max(0, sin(ra + 0.75)), ivory)
        if probe:
            return hand
        # Tunic, curved seams and brass buttons.
        shape(
            bp(
                smooth(
                    [
                        (-0.211, 0.826),
                        (-0.351, 0.481),
                        (-0.382, 0.179),
                        (-0.229, 0.102),
                        (0.036, 0.124),
                        (0.354, 0.136),
                        (0.327, 0.434),
                        (0.157, 0.82),
                    ]
                )
            ),
            "e59a4c",
        )
        shape(
            bp(
                smooth(
                    [
                        (-0.275, 0.738),
                        (-0.369, 0.33),
                        (-0.37, 0.15),
                        (0.028, 0.111),
                        (0.17, 0.151),
                        (0.277, 0.743),
                    ]
                )
            ),
            "267674",
        )
        shape(
            bp(
                smooth(
                    [(-0.281, 0.677), (-0.351, 0.29), (-0.339, 0.171), (-0.195, 0.148), (-0.248, 0.363)]
                )
            ),
            "1d6263",
            None,
        )
        line(bp([(-0.167, 0.632), (0.079, 0.476), (0.15, 0.368), (0.13, 0.152)]), "b5d2ad", 0.009)
        line(bp([(-0.303, 0.194), (-0.12, 0.166), (0.084, 0.186)]), "65a99a", 0.007)
        for v in [0.26, 0.373, 0.483]:
            q = body(0.083, v)
            disk(*q, 0.022, 0.023, "ffcf64")
        shape(bp(ellipse(-0.017, 0.715, 0.368, 0.102, -0.019)), scarlet)
        line(bp([(-0.29, 0.713), (-0.08, 0.68), (0.184, 0.686)]), "f98a54", 0.014)
        shape(bp(ellipse(-0.257, 0.696, 0.094, 0.091, 0.24)), "d84c33", ink, 0.009)
        # Bending ears. The root is rotated by the skull; the tip has its own lag/twitch.
        for side in [-1, 1]:
            rootx = 0.167 * side + 0.015 * yaw - 0.067
            flick = pulse(u, 0.17 + 0.31 * (side > 0), 0.024) - 0.47 * pulse(
                u, 0.212 + 0.31 * (side > 0), 0.049
            )
            drag = 0.32 * speed + 0.083 * dr + 0.14 * fall - 0.19 * land + 0.035 * wind

            alpha = (
                (-0.258 if side < 0 else 0.064)
                + side * (pre * 0.45 + land * 0.38 - 0.09 * launch + 0.08 * air + 0.24 * flick)
                + drag
            )
            L = (0.782 if side < 0 else 0.818) - 0.1 * (land + pre) - 0.04 * air

            def ear(inner):
                pts = []
                for a, b in unit(32):
                    v = (b + 1) * 0.5
                    if inner:
                        v = 0.105 + 0.778 * v
                    shift = L * (
                        v * sin(alpha)
                        + v * v * (0.42 * drag + 0.143 * side * flick + 0.04 * side * wave)
                    )
                    w = (0.122 if not inner else 0.063) * a * (1 + 0.07 * v)
                    pts.append(
                        (
                            rootx + shift + cos(alpha) * w,
                            1.222 + v * L * cos(alpha) - sin(alpha) * w - 0.037 * v * v * abs(drag),
                        )
                    )
                return hp(pts)

            shape(ear(False), ivory)
            shape(ear(True), "f4a589", None)
        # Soft jaw line and cheek turn through the head, with eye lead before the nod.
        outline = hp(
            smooth(
                [
                    (-0.43, 0.959),
                    (-0.417, 1.184),
                    (-0.307, 1.371),
                    (-0.071, 1.447),
                    (0.185, 1.417),
                    (0.35, 1.292),
                    (0.404, 1.118),
                    (0.467, 0.961),
                    (0.397, 0.822),
                    (0.233, 0.746),
                    (-0.052, 0.73),
                    (-0.269, 0.775),
                    (-0.408, 0.865),
                ],
                3,
            )
        )
        shape(outline, "f6deb7")
        shape(
            hp(
                smooth(
                    [
                        (-0.409, 1.01),
                        (-0.368, 1.23),
                        (-0.246, 1.387),
                        (0.122, 1.426),
                        (0.32, 1.31),
                        (0.399, 1.128),
                        (0.441, 0.966),
                        (0.346, 0.832),
                        (0.098, 0.773),
                        (-0.196, 0.818),
                        (-0.372, 0.885),
                    ],
                    3,
                )
            ),
            ivory,
            None,
        )
        center = 0.016 + 0.079 * look + 0.009 * dr
        eyeZ = 1.073 + 0.036 * gl + 0.013 * air
        for side in [-1, 1]:
            ex = center + side * (0.219 - 0.019 * abs(look)) - 0.008 * look
            ey = eyeZ + side * 0.01 * look
            cx = ex + side * 0.013 - 0.021 * look
            hdot(cx, ey - 0.114, 0.071, 0.035, "f7b28c")
            for k in [-1, 1]:
                hl(
                    [(cx + 0.015 * k - 0.006, ey - 0.123), (cx + 0.015 * k + 0.005, ey - 0.107)],
                    "e98872",
                    0.005,
                )
            if eyes < 0.906:
                w = 0.045 * (1 - 0.089 * look * side)
                h = 0.064 * (1 - eyes) * (0.99 + 0.15 * air + 0.08 * joy)
                hdot(ex, ey, w, h, "3e2a2d")
                hdot(ex + 0.002, ey - 0.019 * (1 - eyes), w * 0.75, 0.035 * (1 - eyes), "6d4130")
                hdot(ex + 0.006 + 0.014 * look, ey + 0.007 * gl, 0.026, 0.045 * (1 - eyes), "2e2426")
                hdot(
                    ex + 0.011 + 0.01 * look,
                    ey + 0.026 * (1 - eyes),
                    0.013,
                    0.016 * (1 - eyes),
                    "ffffff",
                )
            else:
                hl(
                    [
                        (ex - 0.05, ey - 0.013),
                        (ex, ey + 0.034 * joy - 0.021 * (1 - joy)),
                        (ex + 0.05, ey - 0.013),
                    ],
                    ink,
                    0.014,
                )
            if name in ("wonder", "clear", "bug", "pole", "rain", "snow", "wheat"):
                by = ey + 0.102 + 0.024 * joy + 0.016 * (side * dr)
                hl(
                    [(ex - 0.034, by - 0.008), (ex, by + 0.009), (ex + 0.035, by - 0.003)],
                    "825240",
                    0.007,
                )
        nose = center + 0.012 * look
        nz1 = 0.995 + 0.024 * gl + 0.005 * sin(f * 0.63)
        if joy > 0.02:
            hdot(nose, nz1 - 0.067, 0.048 * joy, 0.062 * joy, "7c3933")
            hdot(nose, nz1 - 0.086, 0.033 * joy, 0.028 * joy, "fb8262")
        shape(
            hp([(nose - 0.031, nz1 + 0.012), (nose + 0.031, nz1 + 0.012), (nose, nz1 - 0.017)]),
            ink,
            ink,
            0.005,
        )
        for t in (-1, 1):
            hl(
                [
                    (nose, nz1 - 0.014),
                    (nose, nz1 - 0.039),
                    (nose + t * 0.034, nz1 - 0.065),
                    (nose + t * 0.065, nz1 - 0.033),
                ],
                ink,
                0.0085,
            )
            if t * look < 1.04:
                h = 0.393 - 0.042 * max(0, t * look)
                for k in [-1, 1]:
                    hl(
                        [
                            (t * (h - 0.07), 0.949 + 0.035 * k),
                            (t * (h + 0.102), 0.949 + 0.062 * k + 0.014 * wave),
                        ],
                        ink,
                        0.006,
                    )
        if hat:
            shape(
                hp(
                    smooth(
                        [
                            (-0.627, 1.281),
                            (-0.057, 1.559),
                            (0.561, 1.29),
                            (0.632, 1.244),
                            (0.375, 1.219),
                            (-0.45, 1.22),
                        ]
                    )
                ),
                "f0b348",
            )
            for d in [-0.47, -0.292, -0.15, 0.03, 0.207, 0.373, 0.475]:
                hl([(-0.043, 1.493), (d, 1.252)], "b66a2b", 0.006)
            hl([(-0.497, 1.275), (0.02, 1.253), (0.494, 1.27)], "ffdf82", 0.014)
        # Foreground arm crosses the coat only after the head has been inked.
        laa = -1.105 - la * 1.98 + 0.036 * wave
        limb(body(-0.187, 0.599), laa, 0.206 + la * 0.113, "fff1d6")
        if name in ["blossom", "maple", "snow"]:
            # 接触前让花沿弧线靠近手心。接触后每帧跟随手心，再轻轻回弹。
            v = sat((f - 1) / (contact_frame - 1))
            ax = contact[0] + (1 - v) * 1.37 + 0.275 * sin(2.5 * pi * v) * (1 - v**3)
            az = contact[1] + 0.087 + (1 - v) * 2.35 + 0.052 * sin(3 * pi * v)
            if f >= contact_frame:
                ax = hand[0]
                az = hand[1] + 0.087 - 0.019 * pulse(f, contact_frame + 2, 1.5)
            angle = 0.33 + (1 - v) * 4.81 + 0.047 * wave
            if name == "blossom":
                for i in range(5):
                    ang = angle + tau * i / 5
                    disk(ax + 0.061 * cos(ang), az + 0.061 * sin(ang), 0.066, 0.04, "ee6b70", ang)
                disk(ax, az, 0.03, 0.03, "ffcd57")
            elif name == "snow":
                for i in range(6):
                    t = angle + i * pi / 3
                    line([(ax, az), (ax + 0.101 * cos(t), az + 0.101 * sin(t))], "fffef8", 0.013)
                    for k in [-1, 1]:
                        line(
                            [
                                (ax + 0.058 * cos(t), az + 0.058 * sin(t)),
                                (ax + 0.094 * cos(t + 0.29 * k), az + 0.094 * sin(t + 0.29 * k)),
                            ],
                            "fffef8",
                            0.008,
                        )
            else:
                m = []
                for j in range(18):
                    t = angle + j * pi / 9
                    r = [
                        0.153,
                        0.081,
                        0.109,
                        0.074,
                        0.129,
                        0.069,
                        0.115,
                        0.063,
                        0.086,
                        0.046,
                        0.071,
                        0.05,
                        0.095,
                        0.055,
                        0.122,
                        0.08,
                        0.127,
                        0.074,
                    ][j]
                    m.append((ax + r * cos(t), az + r * sin(t)))
                shape(m, "d34b26", "91311b", 0.006)
                line(
                    [
                        (ax - 0.054, az - 0.108),
                        (ax, az),
                        (ax + 0.088 * cos(angle), az + 0.088 * sin(angle)),
                    ],
                    "ffbb43",
                    0.007,
                )
        if jump:
            k = (u - jump[0]) * (N - 1) - jump[1]
            if 0 < k < 10:
                t = k / 10
                for side in (-1, 1):
                    for i in range(3):
                        d = (i + 1) * 0.035
                        disk(
                            dx + side * (0.38 + 0.29 * t + d),
                            0.063 + 4 * t * (1 - t) * (0.074 + d),
                            (0.04 - 0.012 * i) * (1 - t),
                            0.027 * (1 - t),
                            "fff8de",
                            0.3 * side,
                        )
        write_ink(layer, f, paths)

    if name in ["blossom", "maple", "snow"]:
        # 先试算一次接触帧的手心位置。blossom 在第 33 帧接花，改高度后花也会跟着变。
        contact_frame = round(jump[0] * (N - 1) + 1 + jump[1] * 0.42)
        contact = paint(contact_frame, True)
    for f in range(1, N + 1):
        paint(f)
    return ob
