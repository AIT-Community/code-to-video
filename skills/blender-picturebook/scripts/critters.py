"""Articulated ladybird, dragonfly and swallows."""

import math
from math import sin, cos, pi, tau, radians, atan2
from picturebook import Art, obj, rot, move, size


def _ease(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def _twig(art, points, width, colour):
    for a, b in zip(points, points[1:]):
        art.stem(a, b, width, colour, n=5)


def _wing(label, root, location, span, sweep, breadth, side, edge, fill, tint, darktip=True):
    # Hinge runs along the thorax. Swept, gently cambered wing with main veins.
    a = Art()

    def p(t, r=0, layer=0):
        bulge = max(0.0, sin(pi * t)) ** 0.65
        return (
            sweep * (t * 0.65 + 0.35 * t * t) + breadth * r * bulge,
            side * (span * t + 0.003),
            0.058 * span * bulge + layer,
        )

    for j in range(15):
        s = j / 15
        t = (j + 1) / 15
        a.face([p(s, -1), p(t, -1), p(t, 1), p(s, 1)], fill)
        a.face([p(s, -1, 0.0015), p(t, -1, 0.0015), p(t, -0.29, 0.0015), p(s, -0.29, 0.0015)], tint)
        for k in (-1, 1):
            a.stem(p(s, k), p(t, k), 0.0065, edge, n=4)
        a.stem(p(s, -0.28, 0.004), p(t, -0.28, 0.004), 0.0035, edge, n=4)
    for t in (0.26, 0.49, 0.66, 0.81):
        a.stem(p(t, -0.28, 0.004), p(t + 0.077, 0.97, 0.004), 0.003, edge, n=4)
    if darktip:
        a.stem(p(0.76, 1, 0.005), p(0.883, 1, 0.005), 0.013, "a85239", n=5)
    return a.bake(label, location, root)


def insects():
    from picturebook import N

    # Keep the soil edge fixed while the antennae and elytra emerge above it.
    X = 0.016
    Y = 0.18
    a = Art()
    for i, (w, h, c) in enumerate(
        [(0.44, 0.255, "99a85e"), (0.36, 0.214, "a47e46"), (0.294, 0.153, "57452f")]
    ):
        a.oval(X, Y, 0.011 + 0.002 * i, w, h, c, ground=True, n=25)
    for i in range(13):
        t = (i + 0.45) * tau / 13
        a.oval(
            X + 0.35 * cos(t),
            Y + 0.19 * sin(t),
            0.03,
            0.048 + 0.031 * sin(i * 2.1) ** 2,
            0.02 + 0.022 * sin(i * 2.1) ** 2,
            ["816038", "bd9653", "d4b463"][i % 3],
            0.5 * cos(i),
            n=9,
        )
    a.bake("Spring | opening in the soil")
    dark = "352730"
    shell = "e34b2f"
    root = obj("Ladybird | tripods and launch")
    a = Art()
    a.oval(-0.03, 0, 0, 0.245, 0.103, dark, n=32)
    a.oval(-0.046, -0.023, -0.009, 0.208, 0.07, "53302e", n=28)
    for i in range(4):
        a.oval(-0.18 + 0.077 * i, -0.03, -0.023, 0.014, 0.056, "2f2730", 0.14, n=9)
    a.dot(0.13, -0.039, 0.022, 0.12, dark, n=25)
    a.bake("Ladybird | segmented body", parent=root)
    a = Art()
    a.dot(0.057, 0, 0.019, 0.118, dark, n=24)
    a.oval(0.007, -0.009, 0.046, 0.032, 0.064, "ffe5a1", -0.31)
    a.dot(0.099, -0.016, 0.047, 0.042, "251f2a")
    a.dot(0.108, -0.019, 0.057, 0.018, "fff4da")
    a.dot(0.167, -0.012, -0.008, 0.017, "a64c30")
    head = a.bake("Ladybird | head", (0.16, -0.063, 0.009), root)
    feelers = []
    covers = []
    wings = []
    legs = []
    for side in (-1, 1):
        a = Art()
        _twig(a, [(0, 0, 0), (0.018, 0.017 * side, 0.061), (0.064, 0.038 * side, 0.13)], 0.008, dark)
        a.dot(0.064, 0.038 * side, 0.13, 0.017, dark, n=10)
        feelers.append(a.bake("Ladybird | feeler", (0.081 + side * 0.026, side * 0.018, 0.095), head))
        a = Art()
        a.oval(-0.182, 0, 0.065, 0.238, 0.165, dark, -0.14, 32)
        a.oval(-0.182, -0.008, 0.067, 0.226, 0.151, shell if side < 0 else "c33223", -0.14, 32)
        a.oval(-0.174, -0.011, 0.092, 0.205, 0.12, "ed5231" if side < 0 else "cb3926", -0.14, 32)
        for x, z, r in [(-0.309, 0.053, 0.039), (-0.204, 0.143, 0.045), (-0.101, 0.044, 0.043)]:
            a.dot(x, -0.016, z, r, dark, n=17)
        a.oval(-0.273, -0.018, 0.186, 0.056, 0.013, "ffba83", 0.23, n=12)
        covers.append(a.bake("Ladybird | spotted elytron", (0.13, side * 0.138, 0.012), root))
        wings.append(
            _wing(
                "Ladybird | hindwing",
                root,
                (0.004, side * 0.057, 0.038),
                0.53,
                -0.312,
                0.114,
                side,
                "8a603b",
                "fff6d7",
                "ffc980",
                False,
            )
        )
        for j in range(3):
            a = Art()
            a.stem((0, 0, 0), (0, 0, -1), 0.014, dark if side < 0 else "725344", 0.011, n=5)
            a.dot(0, -0.003, 0, 0.013, dark, n=8)
            hip = a.bake("Ladybird | femur", parent=root)
            a = Art()
            a.stem((0, 0, 0), (0, 0, -1), 0.012, dark if side < 0 else "684b3f", 0.008, n=5)
            a.oval(0.006, 0, -0.984, 0.023, 0.074, dark, n=10)
            shin = a.bake("Ladybird | tibia and tarsus", parent=root)
            legs.append((side, j, hip, shin))
    a = Art()
    a.oval(0, 0, 0, 0.263, 0.116, "8a9458", ground=True, n=24)
    shade = a.bake("Ladybird | contact")
    for f in range(1, N + 1):
        u = (f - 1) / (N - 1)
        emerge = _ease(0.046, 0.311, u)
        stride = _ease(0.234, 0.635, u)
        openwing = _ease(0.585, 0.72, u)
        lift = _ease(0.702, 0.927, u)
        air = _ease(0.71, 0.846, u)
        wave = tau * stride * 3.6
        x = X + 0.119 * emerge + 0.779 * stride + 0.684 * _ease(0.72, 1.105, u)
        z = (
            -0.306
            + 0.481 * emerge
            + 0.009 * sin(wave * 2)
            - 0.034 * _ease(0.60, 0.672, u)
            + 0.033 * _ease(0.677, 0.708, u)
        )
        z += 1.248 * lift + 0.057 * air * sin((u - 0.73) * tau * 4.67)
        y = Y + 0.051 * sin(u * 8) - 0.18 * lift
        move(root, f, x, y, z)
        pitch = 14 * (1 - emerge) + 2 * sin(wave) + 10 * sin(pi * lift) + 3 * air * sin(23 * u)
        rot(root, f, y=-pitch, z=-5 * sin(6 * u) - 4 * air)
        move(shade, f, x + 0.06 * air, y, 0.018)
        size(shade, f, (0.001 + 0.998 * _ease(0.31, 0.425, u)) * (1 - 0.65 * lift))
        rot(head, f, y=-10 * sin(18 * u) - 7 * openwing)
        for i, side in enumerate((-1, 1)):
            rot(feelers[i], f, y=side * 19 + 11 * sin(27 * u + i) + 4 * sin(51 * u + i))
            rot(covers[i], f, y=(44 + side * 11) * openwing, z=-side * 26 * openwing)
            unfurl = _ease(0.656, 0.724, u)
            phase = tau * 16 * (u - 0.71)
            size(wings[i], f, 0.0001 + 0.9999 * unfurl)
            rot(
                wings[i],
                f,
                x=side * (18 + 43 * sin(phase + 0.075 * i)),
                y=8 * sin(phase - 1),
                z=side * (63 * (1 - unfurl) + 7 * cos(phase)),
            )
        for side, j, femur, shin in legs:
            lane = j - 1
            angle = wave + pi * (j + (side == 1))
            # Both tripods alternate. Feet sweep backward during stance, fold on liftoff.
            hx = 0.117 * lane
            hz = -0.053
            tx = hx + 0.068 * lane + 0.04 * sin(angle) + side * 0.019 - 0.067 * air
            tz = (
                -0.162
                + 0.008 * side
                + 0.058 * max(0, cos(angle)) * sin(pi * stride) ** 0.5
                + 0.099 * air
            )
            tz -= 0.009 * sin(2 * wave) + math.sin(radians(pitch)) * tx
            kx = (hx + tx) / 2 + 0.046 * (1 if j > 0 else -1)
            kz = (hz + tz) / 2 + 0.044 + 0.017 * cos(angle)
            for bone, x0, z0, x1, z1 in [(femur, hx, hz, kx, kz), (shin, kx, kz, tx, tz)]:
                move(bone, f, x0, side * 0.059, z0)
                rot(bone, f, y=math.degrees(atan2(x0 - x1, z0 - z1)))
                size(bone, f, (1, 1, math.hypot(x1 - x0, z1 - z0)))


def dragonfly():
    from picturebook import N

    root = obj("Dragonfly | dart, dip and recover")
    a = Art()
    dark = "713831"
    rust = "c3402a"
    a.oval(0.075, 0, 0.005, 0.174, 0.096, dark, 0.034, n=24)
    a.oval(0.082, -0.014, 0.02, 0.165, 0.074, rust, 0.034, n=22)
    a.oval(0.058, -0.022, 0.059, 0.102, 0.018, "ffbd60", 0.1, n=14)
    a.dot(0.25, 0, 0.021, 0.102, dark, n=23)
    a.dot(0.252, -0.018, 0.034, 0.083, "af352a", n=23)
    a.dot(0.282, -0.028, 0.048, 0.055, "41282a", n=19)
    a.dot(0.299, -0.043, 0.067, 0.021, "fff3ca", n=15)
    for j in range(3):
        x = 0.072 * j
        _twig(
            a, [(x, 0, -0.048), (x + 0.045, 0.005, -0.113), (x + 0.005, 0.009, -0.159)], 0.008, "493c34"
        )
    a.bake("Dragonfly | head and thorax", parent=root)
    a = Art()
    for j in range(9):
        x = -0.078 * j
        r = 0.037 - 0.0018 * j
        a.stem((x, 0, 0), (x - 0.079, 0, 0), r, [rust, "cf4321", "d4532d"][j % 3], r - 0.002, n=7)
        a.stem((x, 0, 0), (x - 0.012, 0, 0), r + 0.002, dark, n=7)
    a.dot(-0.705, 0, 0, 0.03, dark, n=13)
    abdomen = a.bake("Dragonfly | abdomen", (-0.05, 0.002, 0.008), root)
    wings = []
    for side in (-1, 1):
        for row in (0, 1):
            o = _wing(
                "Dragonfly | %s wing" % ("front" if not row else "rear"),
                root,
                (0.156 - 0.126 * row, 0.042 * side, 0.061),
                0.774 - 0.095 * row,
                0.16 - 0.496 * row,
                0.09 + 0.021 * row,
                side,
                "437472",
                "fff9dc" if side < 0 else "d7f1e4",
                "ffd291" if side < 0 else "84bfab",
            )
            wings.append((side, row, o))
    a = Art()
    a.oval(0, 0, 0, 0.36, 0.09, "599788", ground=True, n=22)
    shade = a.bake("Dragonfly | pond shadow")
    for f in range(1, N + 1):
        u = (f - 1) / (N - 1)
        p = tau * 22 * u
        glide = _ease(0.247, 0.325, u) * (1 - _ease(0.425, 0.503, u))
        dip = _ease(0.37, 0.608, u) * (1 - _ease(0.617, 0.82, u))
        lift = _ease(0.67, 1.16, u)
        x = -0.18 + 1.47 * _ease(0, 0.34, u) + 0.97 * _ease(0.376, 0.71, u) + 1.42 * lift
        z = (
            1.48
            + 0.42 * sin(u * tau * 1.6 + 0.4)
            - 0.88 * dip
            + 0.057 * sin(u * tau * 5.1)
            + 0.57 * lift
        )
        y = -0.874 + 0.24 * sin(u * tau + 0.4)
        move(root, f, x, y, z)
        rot(
            root,
            f,
            x=13 * sin(tau * 1.9 * u),
            y=-5 + 11 * sin(tau * 1.6 * u - 0.93) - 13 * dip,
            z=8 * sin(tau * u + 0.5),
        )
        move(shade, f, x + 0.22, y, 0.096)
        size(shade, f, 0.54 + 0.45 * dip)
        rot(abdomen, f, y=-4.2 * sin(tau * 1.6 * u) - 24 * dip + 2 * sin(p * 0.5))
        for side, row, o in wings:
            q = p - row * 1.41 + 0.13 * side
            rot(
                o,
                f,
                x=side * (12 + (41 - 37 * glide) * sin(q)),
                y=7 * cos(q),
                z=side * (6 - 5 * glide) * cos(q),
            )

    # At 65–66 the tip brushes the water at (1.26,-.96). Rings stay behind.
    for j in range(2):
        a = Art()
        for i in range(42):
            t, s = tau * i / 42, tau * (i + 1) / 42
            a.stem((cos(t), sin(t), 0), (cos(s), sin(s), 0), 0.017, "fff5c7", n=4)
        r = a.bake("Dragonfly | wake", (1.26, -0.96, 0.021))
        for f in range(65 + j * 5, N + 1):
            t = min(1, (f - 65 - j * 5) / 36)
            size(r, f, 0.001 + (0.93 - 0.15 * j) * (1 - (1 - t) ** 2))
            move(r, f, 1.26, -0.96, 0.023 - 0.057 * _ease(0.7, 1, t))
    for j in range(3):
        a = Art()
        a.dot(0, 0, 0, 0.027, "fffce1", n=10)
        drop = a.bake("Dragonfly | droplet")
        for f in range(65, 78):
            t = min(1.0, (f - 65) / (8 + j))
            move(
                drop,
                f,
                1.26 + [-0.22, 0.12, 0.234][j] * t,
                -0.966 - 0.155 * t,
                0.013 + [0.59, 0.84, 0.37][j] * t * (1 - t),
            )
            size(drop, f, 4 * t * (1 - t))


def birds():
    from picturebook import N, name

    # Staggered wing beats, forked tails and a short glide for the distant swallows.
    for j in range(3):
        dark = ["324552", "455c5f", "3a5051"][j]
        root = obj("Swallow | course %d" % (j + 1))
        a = Art()
        a.oval(0, 0, 0, 0.157, 0.046, dark, 0.075, n=16)
        a.dot(0.112, -0.005, 0.029, 0.05, dark, n=13)
        a.flat([(0.137, 0.048), (0.213, 0.037), (0.139, 0.017)], -0.007, dark)
        a.flat(
            [(-0.09, 0.023), (-0.297, 0.048), (-0.184, -0.016), (-0.306, -0.091), (-0.083, -0.026)],
            0,
            dark,
        )
        a.bake("Swallow | forked tail", parent=root)
        wings = []
        for side in (-1, 1):
            a = Art()
            a.face(
                [
                    (-0.083, 0, 0),
                    (0.093, 0, 0),
                    (0.092, 0.187 * side, 0.036),
                    (0.04, 0.303 * side, 0.046),
                    (-0.066, 0.261 * side, 0.019),
                ],
                dark,
            )
            arm = a.bake("Swallow | arm", (0, side * 0.009, 0.015), root)
            a = Art()
            a.face(
                [
                    (-0.072, -0.038 * side, -0.021),
                    (0.029, -0.038 * side, 0.011),
                    (0.053, 0.012 * side, 0.011),
                    (-0.068, 0.237 * side, 0.008),
                    (-0.066, 0.13 * side, -0.013),
                ],
                dark,
            )
            tip = a.bake("Swallow | primary feathers", (0, 0.284 * side, 0.038), arm)
            wings.append((side, arm, tip))
        root.scale = (0.85 - 0.12 * j,) * 3
        for f in range(1, N + 1):
            u = (f - 1) / (N - 1)
            p = tau * (f / 10.55 + j * 0.28)
            glide = _ease(0.15 + j * 0.13, 0.27 + j * 0.13, u) * (
                1 - _ease(0.43 + j * 0.13, 0.50 + j * 0.13, u)
            )
            # Use shallower clearance in the elevated paddy and street shots.
            base = {"rice": 1.88, "lamp": 2.76, "heat": 3.15}.get(name, 3.39)
            x = -4.88 - j * 1.05 + 9.8 * u
            y = 4.04 + j * 0.58 - 0.69 * sin(pi * u)
            z = base + 0.24 * sin(tau * u + 0.74 * j) - 0.142 * j + 0.071 * sin(p - 0.97) * (1 - glide)
            move(root, f, x, y, z)
            rot(
                root,
                f,
                x=-12 + 15 * sin(tau * u),
                y=-5 + 7 * sin(tau * u - 0.9),
                z=-46 + 15 * sin(tau * u + 0.27),
            )
            for side, arm, tip in wings:
                rot(arm, f, x=side * (5 + (1 - glide) * 52 * sin(p)))
                rot(
                    tip,
                    f,
                    x=side * (-8 + 25 * (1 - glide) * sin(p - 0.87)),
                    z=side * 8 * (1 - glide) * (1 - cos(p)),
                )
