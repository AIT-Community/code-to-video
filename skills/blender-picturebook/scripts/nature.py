# All animation samples live inside the .blend. No frame handlers or drivers.
def breeze(mode="petal", density=32):
    from picturebook import Art, N, name, key
    import math as M
    import random as random_module
    from array import array

    rng = random_module.Random("solar/nature/3/" + name + "/" + mode)
    U, choose = rng.uniform, rng.choice
    sn, cs, T = M.sin, M.cos, M.tau

    def clamp(x):
        return max(0.0, min(1.0, x))

    def smooth(x):
        x = clamp(x)
        return x * x * (3 - 2 * x)

    def bake(label, draw):
        # One constant-topology object per weather layer. Key each absolute shape at
        # exactly its integer frame, so even a 1-frame splash can be edited directly.
        a = Art()
        draw(a, 0.0)
        ob = a.bake(label + " | " + name)
        ob["samples_per_second"] = 24
        ob["animation"] = "Absolute shape keys at the scene frame rate"
        base = ob.shape_key_add(name="F001", from_mix=False)
        shape = ob.data.shape_keys
        shape.use_relative = False
        shape.name = label + " | " + name
        base.interpolation = "KEY_LINEAR"
        count = len(a.v)
        key(shape, "eval_time", 1, base.frame)
        for f in range(2, N + 1):
            a = Art()
            draw(a, (f - 1) / 24.0)
            assert len(a.v) == count
            block = ob.shape_key_add(name=f"F{f:03}", from_mix=False)
            block.interpolation = "KEY_LINEAR"
            block.data.foreach_set("co", array("f", (v for point in a.v for v in point)))
            key(shape, "eval_time", f, block.frame)
        shape.eval_time = 0.0
        return ob

    if mode == "rain":
        # Each drop has an impact point and a separate flight clock, including
        # the ones that are already in flight when we cut to this shot.
        drops = []
        for i in range(max(38, round(density * 0.29))):
            front = i % 7 == 0
            ground_x = choose([U(-4.9, -3.85), U(-0.37, 3.75)]) if front else U(-6.1, 4.83)
            y = U(-2.5, -0.84) if front else U(0.53, 5.1)
            speed = U(6.9, 9.85)
            length = U(0.142, 0.305) if front else U(0.10, 0.22)
            period = U(0.7, 1.0)
            drops.append(
                (
                    ground_x,
                    y,
                    speed,
                    length,
                    period,
                    U(0, period),
                    U(0.11, 0.17),
                    U(0.006, 0.010) if front else U(0.0035, 0.0075),
                    choose(["e9f5ee", "effde6", "d1e7de", "f4fae6"]),
                )
            )
        hits = []
        for i in range(10):
            # Most impacts sit beyond the rabbit, visible between the seedlings.
            x, y = [
                (-0.68, -0.72),
                (0.3, -1.0),
                (1.6, -0.52),
                (-2.76, -0.64),
                (2.46, -0.94),
                (1.04, -0.29),
                (-0.95, 0.34),
                (0.16, 0.62),
                (2.94, 0.7),
                (1.82, 0.55),
            ][i]
            period = U(0.99, 1.33)
            offset = i * 0.117 + U(0.0, 0.06)
            for n in range(5):
                hits.append(
                    (
                        x + U(-0.25, 0.25),
                        y + U(-0.11, 0.11),
                        U(0.125, 0.25),
                        U(0.084, 0.20),
                        U(0.067, 0.16),
                    )
                )
            drops.append((x, y, U(6.8, 8.2), 0.27, period, offset, 0.136, 0.010, "f5fff3"))

        def draw_rain(a, t):
            for i, (x, y, speed, length, period, offset, slope, r, c) in enumerate(drops):
                age = (t - offset + period * 0.06) % period - period * 0.94
                z = -speed * age
                # Truncate the streak at the surface, then recycle above frame.
                z0 = max(0.014, z)
                z1 = max(0.014, z + length)
                r *= clamp((z1 - z0) / length * 4.0)
                k = slope + 0.027 * sn(t * 3.7 + y * 0.34) + 0.011 * sn(8 * t)
                x0 = x + z0 * k
                x1 = x + z1 * k
                a.face(
                    [(x0 - r, y, z0), (x0 + r, y, z0), (x1 + r * 0.26, y, z1), (x1 - r * 0.26, y, z1)], c
                )
                if i < len(drops) - 10:
                    continue
                age = (t - offset) % period
                index = i - len(drops) + 10
                u = clamp(age / 0.37)
                # A low crown, with three short ballistic sprays and a widening ring.
                ring = 0.012 + 0.23 * (1 - (1 - u) ** 1.65)
                thick = 0.014 * (1 - u) ** 0.74 * (1 if age >= 0 else 0)
                for j in range(16):
                    v = j * T / 16
                    w = (j + 0.906) * T / 16
                    a.face(
                        [
                            (x + cs(angle) * rad, y + sn(angle) * rad, 0.019)
                            for angle, rad in [
                                (v, ring - thick),
                                (v, ring + thick),
                                (w, ring + thick),
                                (w, ring - thick),
                            ]
                        ],
                        "edffeb",
                    )
                for j in range(3):
                    xx, yy, d, h, dist = hits[index * 5 + j]
                    p = clamp(age / d)
                    X = x + (xx - x) * p + (-1 if j == 0 else 1) * dist * p
                    Y = y + (yy - y) * p - 0.03
                    r = 0.018 * (1 - p) ** 0.58 * (1 if age >= 0 else 0)
                    a.oval(X, Y, 0.022 + h * 4 * p * (1 - p), r, r * 1.58, "f3ffee", 0.58 - j * 0.61, 6)

        return bake("Spring shower", draw_rain)
    if mode == "snow":
        flakes = []
        for i in range(max(45, round(1.26 * density))):
            front = i % 9 == 0
            y = U(-3.1, -0.47) if front else U(0.72, 6.4)
            x = choose([U(-5.72, -4.4), U(0.04, 5.0)]) if front else U(-7.62, 7.62)
            r = U(0.039, 0.072) if front else U(0.018, 0.046) * max(0.61, 1.0 - y * 0.061)
            p = U(0, T)
            flakes.append(
                (
                    x,
                    y,
                    U(0, 6.05),
                    r,
                    p,
                    U(0.57, 1.07),
                    U(0.083, 0.29),
                    U(1.5, 3.0),
                    front,
                    choose(["ffffff", "fffcf8", "edf6f6", "f5fcff"]),
                )
            )

        def snow(a, t):
            for j, (x, y, z, r, p, v, d, w, front, c) in enumerate(flakes):
                h = (z - t * v + 0.048 * sn(t * 2.35 + p)) % 6.05
                X = x + 0.133 * t + d * sn(t * w + p) + 0.088 * cs(2.2 * t + 0.39 * y)
                Y = y + 0.211 * cs(t * w * 0.72 + p)
                r *= smooth(h / 0.135) * (0.92 + 0.088 * sn(5 * t + p))
                a.dot(X, Y, h, r, c, n=(11 if front else 7))
                if front and j % 27 == 0:
                    # A few six-point ice crystals pass closest to the lens.
                    for k in range(6):
                        u = t * 0.88 + p + T * k / 6
                        a.oval(X + r * cs(u), Y - 0.002, h + r * sn(u), r * 0.95, r * 0.177, c, u, n=5)

        return bake("Falling snow", snow)
    isleaf = mode == "maple"
    count = max(6, round(density * (1.13 if isleaf else 1.44)))
    # Two curled lobes with a notch for each blossom, serrated lobes and a
    # separate stalk on each maple leaf. Hinge the halves about the middle vein.
    if isleaf:
        edge = [
            (0.0, -0.48),
            (0.59, -0.61),
            (0.51, -0.31),
            (0.96, -0.03),
            (0.66, 0.039),
            (0.83, 0.52),
            (0.38, 0.29),
            (0.28, 0.61),
            (0.19, 0.57),
            (0.0, 1.15),
        ]
        pigments = [
            ("d05223", "f77c2b"),
            ("b53624", "e75722"),
            ("e58621", "ffc041"),
            ("be3a24", "ff782d"),
        ]
    else:
        edge = [
            (0, -0.92),
            (0.29, -0.5),
            (0.48, -0.12),
            (0.51, 0.28),
            (0.43, 0.64),
            (0.24, 0.84),
            (0.1, 0.76),
            (0, 0.49),
        ]
        pigments = [
            ("f6978a", "ffbba8"),
            ("e96765", "fa9687"),
            ("ffded1", "fff3e4"),
            ("ffc1b5", "ffdbcd"),
        ]
    sparse = name in ("pole", "wonder")
    leaves = []
    direction = 1 if isleaf else -1
    for i in range(count):
        front = i % 6 == 0 and not sparse
        phase = U(0, T)
        depth = U(-2.2, -0.88) if front else U(0.64, 3.77)
        x = U(-6.6, 5.6) if isleaf else U(-4.7, 7.4)
        if sparse:
            x = U(-6.35, 3.5)
            if name == "wonder":
                x = U(-4.6, 0.01)
        if front:
            x = U(0.28, 3.18) if isleaf else U(1.94, 5.54)
        if name == "blossom" and i < 8:
            x = U(1.63, 4.04)
        z = U(0.0, 6.25)
        radius = U(0.063, 0.124) if isleaf else U(0.048, 0.122)
        if sparse:
            radius *= 0.73
        if front:
            radius *= 1.42
        if name == "blossom" and i < 4:
            z = 2.35 + 0.37 * i
            radius = 0.116 + 0.013 * i
        speed = U(0.68, 1.08)
        leaves.append(
            (
                x,
                depth,
                z,
                radius,
                phase,
                speed,
                U(0.21, 0.53),
                U(1.7, 3.2),
                U(2.1, 5.7),
                front,
                choose(pigments),
            )
        )

    def fall(a, t):
        for i, (x, y, z, r, p, v, d, w, s, front, (dark, highlight)) in enumerate(leaves):
            age = t * w + p
            # Follow the breeze, briefly cup upward, roll around the stem, then descend.
            h = (z - v * t + 0.099 * cs(2 * age) + 0.044 * sn(3.6 * t + p)) % 6.25
            X = (
                x
                + direction * ((0.264 if sparse else 0.615) * t + 0.24 * sn(2.07 * t + p * 0.21))
                + d * sn(age)
            )
            Y = y + 0.215 * cs(age * 0.71)
            if front and not isleaf:
                X = max(-0.06, X) + 0.071 * sn(age + 0.56)
            r *= smooth(h / 0.15)
            tip = 0.71 * cs(age) + 0.43 * sn(age * 0.74) + (0.5 if isleaf else 1.13)
            roll = s * t + p + 0.272 * sn(age)
            co, si = cs(tip), sn(tip)
            cr, sr = cs(roll), sn(roll)

            def warp(u, g):
                fold = abs(u) * 0.238
                along = u * cr - fold * sr
                return (
                    X + r * (along * co + g * si),
                    Y + r * (u * sr + fold * cr),
                    h + r * (g * co - along * si),
                )

            a.face([warp(u, g) for u, g in edge], dark)
            a.face([warp(-u, g) for u, g in reversed(edge)], highlight)
            if isleaf:
                a.face(
                    [warp(-0.032, -0.4), warp(0.032, -0.4), warp(0.058, -0.89), warp(0.011, -0.91)],
                    "944227",
                )

    return bake("Maple gust" if isleaf else "Drifting petals", fall)
