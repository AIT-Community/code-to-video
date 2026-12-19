"""Blender Workbench sets. All coordinates use +Z up and +X screen-right."""

import bpy
import math
from math import sin, cos, pi, radians, atan2
from mathutils import Vector
import random as R

B, C = bpy.data, bpy.context
rnd = R.uniform
pick = R.choice
tau = 2 * pi


def rgb(c):
    return [int(c[i : i + 2], 16) / 255 for i in (0, 2, 4)]


def mix(a, b, t):
    t = max(0, min(1, t))
    return "".join("%02x" % round((x * (1 - t) + y * t) * 255) for x, y in zip(rgb(a), rgb(b)))


def col(c):
    return tuple((x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in rgb(c)) + (1,)


mats = {}


def material(c):
    if c not in mats:
        m = B.materials.new("Pigment " + c)
        m.diffuse_color = col(c)
        mats[c] = m
    return mats[c]


def obj(n, data=None, loc=(0, 0, 0), par=None):
    o = B.objects.new(n, data)
    sc.collection.objects.link(o)
    o.parent = par
    o.location = loc
    return o


def key(o, attr, f, x):
    setattr(o, attr, x)
    o.keyframe_insert(data_path=attr, frame=max(1, round(f)))


def size(o, f, s):
    key(o, "scale", f, (s, s, s) if isinstance(s, (int, float)) else s)


def move(o, f, *xyz):
    key(o, "location", f, xyz)


def rot(o, f, x=0, y=0, z=0):
    key(o, "rotation_euler", f, (radians(x), radians(y), radians(z)))


def pop(o, t, length, scale=1):
    # Scale samples preserve the bounce of the sun, the moon and the opening buds.
    samples = (
        0.035,
        0.024248711,
        0.787021089,
        1.185118374,
        0.99378709,
        0.996696105,
        1.037392263,
        0.967323365,
        0.99215179,
        1.006666667,
        1,
    )
    for j, v in enumerate(samples):
        size(o, t + length * j / 10, scale * (0.15 + 0.85 * v))


class Art:
    def __init__(a):
        a.v = []
        a.f = []
        a.c = []

    def face(a, pts, c):
        n = len(a.v)
        a.v.extend(pts)
        a.f.append(tuple(range(n, n + len(pts))))
        a.c.append(c)

    def flat(a, pts, y, c):
        a.face([(x, y, z) for x, z in pts], c)

    def oval(a, x, y, z, w, h, c, ang=0, n=18, ground=False):
        s, co = sin(ang), cos(ang)
        pts = []
        for i in range(n):
            u = w * cos(i * tau / n)
            v = h * sin(i * tau / n)
            dx = u * co - v * s
            dz = v * co + u * s
            pts.append((x + dx, y + dz, z) if ground else (x + dx, y, z + dz))
        a.face(pts, c)

    def dot(a, x, y, z, r, c, n=16):
        a.oval(x, y, z, r, r, c, n=n)

    def box(a, x, y, z, w, d, h, c, side=None, top=None):
        v = [
            (x + i * w / 2, y + j * d / 2, Z)
            for Z in [z, z + h]
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        for i in range(4):
            a.face(
                [v[i], v[(i + 1) % 4], v[4 + (i + 1) % 4], v[i + 4]],
                c if i % 2 == 0 else (side or mix(c, "122d41", 0.19)),
            )
        a.face(v[4:], top or c)

    def stem(a, p, q, r, c, r2=None, n=7, shade=False):
        p = Vector(p)
        q = Vector(q)
        v = (q - p).normalized()
        x = v.orthogonal().normalized()
        y = v.cross(x)
        ring = [x * cos(tau * i / n) + y * sin(tau * i / n) for i in range(n)]
        A = [tuple(p + r * u) for u in ring]
        D = [tuple(q + (r if r2 is None else r2) * u) for u in ring]
        for i in range(n):
            a.face(
                [A[i - 1], A[i], D[i], D[i - 1]],
                mix(c, "352434", 0.22 * (0.5 + 0.5 * ring[i][0])) if shade else c,
            )
        a.face(D, c)

    def bake(a, n, loc=(0, 0, 0), parent=None):
        mesh = B.meshes.new(n)
        mesh.from_pydata(a.v, [], a.f)
        mesh.update()
        mi = {c: i for i, c in enumerate(dict.fromkeys(a.c))}
        for c in mi:
            mesh.materials.append(material(c))
        mesh.polygons.foreach_set("material_index", [mi[c] for c in a.c])
        return obj(n, mesh, loc, parent)


def cam(x=0, z=1.28, w=10, tilt=11, slide=0.28, push=0.92, yaw=0, aim=0):
    """以开头和结尾的两次取景控制镜头。slide 是横移量，push 小于 1 时向主体推进。"""
    global camera
    camera = obj("Lens | " + name, B.cameras.new("Lens " + name))
    sc.camera = camera
    camera.data.lens = 49
    camera.data.clip_end = 220
    for f, q in [(1, -0.5), (N, 0.5)]:
        D = w * (1 if f == 1 else push) * 49 / 36
        u = radians(tilt)
        v = radians(yaw + q * 2)
        t = Vector((x + slide * q, aim, z))
        p = t + Vector((D * sin(v) * cos(u), -D * cos(v) * cos(u), D * sin(u)))
        move(camera, f, *p)
        key(camera, "rotation_euler", f, (t - p).to_track_quat("-Z", "Y").to_euler())
    sc.frame_set(1)
    C.view_layer.update()


def setup(s, length):
    s.render.engine = "BLENDER_WORKBENCH"
    s.render.resolution_x = 1920
    s.render.resolution_y = 1080
    s.render.resolution_percentage = 100
    s.render.fps = 24
    s.render.fps_base = 1
    s.render.film_transparent = False
    s.render.image_settings.media_type = "IMAGE"
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96
    s.render.use_file_extension = True
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.view_settings.exposure = 0
    s.view_settings.gamma = 1
    s.display.render_aa = "5"
    sh = s.display.shading
    sh.light = "FLAT"
    sh.color_type = "MATERIAL"
    sh.show_cavity = False
    sh.show_shadows = False
    sh.show_specular_highlight = False
    s.world = B.worlds.new("Paper")
    s.world.color = col("f7e9c9")[:3]
    s.frame_start = 1
    s.frame_end = length
    s.frame_step = 1


# Draw the hare with GP stroke and fill materials, acting poses exposed on the timeline.
ink = "392e32"
ivory = "fff7dc"
scarlet = "c5402d"


def smooth(points, k=2, closed=True):
    for _ in range(k):
        out = []
        for p, q in zip(points, points[1:] + (points[:1] if closed else [])):
            out.extend([(p[0] * t + q[0] * (1 - t), p[1] * t + q[1] * (1 - t)) for t in (0.75, 0.25)])
        points = out if closed else [points[0]] + out + [points[-1]]
    return points


palettes = {
    "spring": "a2d2c6 fff2cc b1c9b2 81af9e 488879 c9d78b 739c60 f78c77 ffcbc0 fff2da",
    "summer": "7dc6c9 fff6c9 99c1ac 569b90 326e69 e3c96d 9fad52 447c54 7fa853 b8c75b",
    "autumn": "f0bd81 fff2c2 dab888 b78961 826953 eeb363 b96737 ac4030 e35526 ff9d36",
    "winter": "98b9cd fff3de b3c6d0 87a2b4 4e687e e8f0ef 9dbbcc 688b9a c6d8dc fdf8ed",
    "court": "f4ccb0 fff1d0 c6c5a8 96ac99 729581 efcf99 9d9e59 b54d35 eb7042 f9a453",
}


def palette(season):
    global sky, light, far, mid, near, soil, leaf, tree1, tree2, tree3, shadow, colour
    colour = season
    sky, light, far, mid, near, soil, leaf, tree1, tree2, tree3 = palettes[season].split()
    shadow = mix(soil, "472536", 0.24)


def landscape(a, sun=True, ground=True):
    # Gradated sky on a remote cyclorama, color-block silhouettes at different depths.
    for j in range(86):
        z = -3 + j * 0.31
        a.flat([(-55, z), (55, z), (55, z + 0.315), (-55, z + 0.315)], 44, mix(light, sky, (z - 1) / 15))
    if sun:
        a.dot(6.3, 25, 5.5, 1.69, "ffefb4", 64)
        a.dot(6.3, 24.98, 5.5, 1.56, "ee7544", 64)
    for j in range(16):
        x = rnd(-19, 19)
        z = rnd(3, 10)
        w = rnd(0.7, 2.6)
        for i in range(6):
            a.oval(
                x + rnd(-0.9, 0.9) * w,
                21 + j * 0.06,
                z + rnd(-0.22, 0.22),
                rnd(0.2, 1.1) * w,
                rnd(0.07, 0.18),
                "fff3d2",
            )
    for j, (y, c) in enumerate([(19, far), (13, mid), (8, near)]):
        phase = rnd(-4, 4)

        def hh(u):
            return (
                0.65
                + (0.29 - 0.06 * j) * (sin(u * 0.72 + phase) + 0.32 * cos(u * 1.9) + 0.12 * sin(4 * u))
                + 0.19 * sin(u * 0.98 + 2)
            ) * (4.35 - 1.41 * j)

        points = [(x * 0.18, hh(x * 0.18) + rnd(-0.064, 0.064)) for x in range(-151, 151)]
        a.flat(points + [(28, -3), (-28, -3)], y, c)
        for i, (x, z) in enumerate(points):
            if j > 0 and abs(x) < 15:
                h = rnd(0.06, 0.27)
                a.flat([(x - 0.075, z - 0.16), (x, z + h), (x + 0.08, z - 0.16)], y - 0.02, c)
                if i % 4 == 0:
                    a.oval(x, y - 0.06, z - 0.46, rnd(0.08, 0.59), 0.018, mix(c, light, 0.11))
    if ground:
        a.box(0, 2, -0.28, 60, 25, 0.28, soil)
        for i in range(145):
            x = rnd(-10, 10)
            y = rnd(-3.25, 6)
            if y < 1 and abs(x) < 4:
                continue
            a.oval(
                x,
                y,
                0.005,
                rnd(0.016, 0.22),
                rnd(0.01, 0.066),
                pick([shadow, mix(soil, light, 0.54)]),
                n=8,
                ground=True,
            )


def house(a, x, y, s=1, winter=False):
    # Courtyard pavilion with a curved tiled gable, ridge ornaments and latticework.
    dark = "30474a"
    wood = "9a462c"
    white = "ffedc6"
    a.box(x, y, 0, 3.5 * s, 2.3 * s, 1.59 * s, white)
    a.box(x, y, 0.01, 3.9 * s, 2.5 * s, 0.16 * s, "726656")
    for dx in (-1.62, -0.61, 0.61, 1.62):
        a.box(x + dx * s, y - 1.21 * s, 0.14 * s, 0.12 * s, 0.12 * s, 1.59 * s, wood)
    for k in (-1.12, 0, 1.12):
        z = 0.16 if k == 0 else 0.59
        a.box(x + k * s, y - 1.17 * s, z * s, 0.78 * s, 0.06 * s, (1.43 - z) * s, "67392c")
        for j in range(4):
            a.box(
                x + (k - 0.3 + j * 0.2) * s,
                y - 1.205 * s,
                0.76 * s,
                0.148 * s,
                0.02 * s,
                0.54 * s,
                "f1ab56",
            )
        a.box(x + k * s, y - 1.218 * s, 1.07 * s, 0.8 * s, 0.02 * s, 0.042 * s, wood)

    def p(u, v):
        return (
            x + u * s * (1.74 + 0.46 * abs(v)),
            y + v * 1.54 * s,
            (1.57 + 0.92 * (1 - abs(v)) ** 1.7 + 0.199 * u**8) * s,
        )

    for i in range(32):
        u = -1 + i / 16
        for j in range(-5, 5):
            v = j / 5
            a.face(
                [p(u, v), p(u + 1 / 16, v), p(u + 1 / 16, v + 0.2), p(u, v + 0.2)],
                ("f4f7eb" if winter else ["384e51", "465a5d", "3e5358"][i % 3]),
            )
        a.stem(p(u, -1), p(u + 1 / 16, -1), 0.064 * s, dark, n=4)
        a.stem(p(u, 0), p(u + 1 / 16, 0), 0.08 * s, dark, n=4)
    for t in [-1, 1]:
        a.stem(p(t, 0), p(1.07 * t, 0), 0.09 * s, dark, 0.026 * s)
        X = x + 1.68 * t * s
        Y = y - 1.62 * s
        a.box(X, Y, 1.32 * s, 0.1 * s, 0.1 * s, 0.23 * s, wood)
        a.oval(X, Y - 0.05, 1.205 * s, 0.135 * s, 0.192 * s, "cd3023")
        a.oval(X - 0.03 * s, Y - 0.065, 1.205 * s, 0.069 * s, 0.177 * s, "f15c29")
        a.box(X, Y, 0.87 * s, 0.055 * s, 0.04 * s, 0.169 * s, "e3a03f")


def wall(a, x, y, w=22):
    a.box(x, y, 0.0, w, 0.24, 1.12, "f6dfb9")
    a.box(x, y, 0.015, w, 0.28, 0.22, "a38669")
    a.box(x, y, 1.12, w, 0.5, 0.12, "435054")
    for j in range(int(w * 6)):
        X = x - w / 2 + j / 6
        a.stem((X, y - 0.26, 1.2), (X, y + 0.26, 1.2), 0.066, "61716d", n=6)


def tree(a, x, y, s, lean=1, blossoms=False):
    bark = "553e34" if colour != "winter" else "424954"

    def p(x1, y1, z1):
        return (x + x1 * s * lean, y + y1 * s, z1 * s)

    a.oval(x, y, 0.011, 1.35 * s, 0.46 * s, shadow, ground=True)
    a.stem(p(0, 0, 0), p(0.11, 0, 1.25), 0.165 * s, bark, 0.094 * s, shade=True)
    for j in range(10):
        ang = j * 2.4
        d = rnd(0.55, 1.55)
        u, v = d * cos(ang), 0.68 * sin(ang)
        h = rnd(2.4, 3.36) - abs(u) * 0.37
        base = p(0.09, 0, rnd(0.78, 1.23))
        elbow = p(u * 0.54, v * 0.6, h * 0.69)
        a.stem(base, elbow, 0.068 * s, bark, 0.044 * s)
        a.stem(elbow, p(u, v, h), 0.046 * s, bark, 0.011 * s)
        a.stem(elbow, p(u - 0.36, v, h - 0.12), 0.034 * s, bark, 0.008 * s)
        if colour == "winter" and not blossoms:
            a.stem(p(u - 0.36, v, h - 0.12), p(u - 0.25, v, h + 0.08), 0.013 * s, bark, 0.005 * s)
            if j % 3:
                continue
        for n in range(19):
            dx = u + rnd(-0.58, 0.58)
            dy = v + rnd(-0.35, 0.3)
            dz = h + rnd(-0.33, 0.34)
            cx, cy, cz = p(dx, dy, dz)
            r = s * rnd(0.07, 0.36)
            shade = pick([tree1, tree2]) if dz < h else pick([tree2, tree3])
            if blossoms:
                shade = pick(["dd5042", "ea7352", "fa9a74", "fff1ca"])
                r *= 0.59
            a.oval(cx, cy, cz, r * 1.22, r * 0.84, shade, rnd(-0.42, 0.42), n=10)
            for _ in range(2):
                a.oval(
                    cx + rnd(-r, r),
                    cy - 0.022,
                    cz + rnd(-r, r),
                    r * 0.24,
                    r * 0.128,
                    tree3 if not blossoms else "ffd793",
                    rnd(-0.9, 0.9),
                    n=6,
                )


def foliage(a, side, depth=-2.2, zbase=0, clr=None):
    for j in range(66):
        x = side * rnd(2.68, 5.1)
        y = depth + rnd(-0.58, 0.58)
        h = rnd(0.12, 0.57) + 0.4 * (abs(x) - 2.7)
        c = clr or pick([leaf, near, mix(near, "123a3b", 0.55)])
        a.oval(x, y, zbase + 0.23 * h, 0.13 * h, 0.61 * h, c, rnd(-0.92, 0.92), n=10)
        if j % 6 == 0 and colour != "winter":
            a.stem((x, y, zbase), (x + 0.12, y, zbase + 0.78 * h), 0.009, c, n=4)
            flower(
                a,
                x + 0.12,
                y - 0.014,
                zbase + 0.78 * h,
                rnd(0.045, 0.14),
                pick(["fff6cf", "ef7252", "ffd568"]),
            )


def flower(a, x, y, z, r, c):
    for i in range(5):
        t = tau * i / 5
        a.oval(x + r * 0.56 * cos(t), y, z + r * 0.56 * sin(t), 0.53 * r, 0.36 * r, c, t, n=11)
    a.dot(x, y - 0.012, z, 0.288 * r, "f5ae2d", 11)


def yard(a, winter=False):
    landscape(a, False)
    wall(a, 0, 4.65)
    house(a, 4.6, 4, 1.24, winter)
    house(a, -6.3, 5.12, 0.97, winter)
    tree(a, -4.32, 2, 1.46)
    tree(a, 5.36, 2, 1.2, -1)
    for k in (-1, 1):
        foliage(a, k)
    for j in range(45):
        x = rnd(-6.4, 6.4)
        y = rnd(0.9, 3.9)
        a.oval(x, y, 0.01, rnd(0.018, 0.124), 0.038, pick([tree1, tree2, tree3]), rnd(0, 3), 7, True)


def pole(a, variant):
    islamp = variant == "lamp"
    H = 2.24
    X = -1.26
    Y = -0.12
    if islamp:
        a.stem((X, Y, 0), (X, Y, H), 0.068, "284958", 0.047, shade=True)
        a.stem((X, Y, 0.04), (X, Y, 0.36), 0.143, "314647", 0.084, shade=True)
        a.stem((X, Y, H - 0.3), (X, Y, H), 0.13, "ffca68", 0.18, n=6)
        a.stem((X, Y, H), (X, Y, H + 0.17), 0.25, "253d47", 0.028)
    else:
        a.stem((X, Y, 0), (X, Y, H), 0.066, "916433", 0.056, n=12, shade=True)
        a.stem((X - 0.029, Y - 0.056, 0), (X - 0.029, Y - 0.049, H), 0.014, "f9c862")
        for i in range(5):
            a.stem((X, Y, H * i / 5), (X, Y, H * i / 5 + 0.04), 0.076, "6c522b", 0.07)
        for i in range(3):
            a.stem((X, Y, H - 0.062 * i - 0.042), (X, Y, H - 0.062 * i), 0.078, scarlet)
        a.box(X + H, Y - 0.26, 0.009, 2.07 * H, 0.016, 0.008, "946941")
        for j in range(21):
            a.box(
                X + j * H / 10, Y - 0.26, 0.013, 0.014, 0.155 if j % 5 == 0 else 0.066, 0.008, "926440"
            )
    lengths = {
        "pole": [(1, 0.85), (76, 0.85), (116, 0.30), (158, 0.30), (198, 2), (N, 2)],
        "wonder": [(1, 2)],
        "angle": [(1, 2), (46, 0.3), (89, 2), (N - 12, 0.3)],
        "lamp": [(1, 1.49), (77, 1.49), (N, 0.905)],
        "short": [(1, 0.91), (N * 0.73, 0.3)],
        "long": [(1, 1), (N * 0.67, 2)],
        "outro": [(1, 0.9), (N, 0.56)],
    }[variant]
    a2 = Art()
    a2.box(H / 2, 0, 0.0, H, 0.138, 0.006, "524858")
    a2.oval(H, 0, 0.006, 0.035, 0.067, "524858", ground=True)
    o = a2.bake("Noon shadow | north", (X, Y, 0.022))
    marker = Art()
    marker.dot(0, 0, 0, 0.061, "bd4229")
    mark = marker.bake("Shadow tip", (X, Y, 0.063))
    for f, length in lengths:
        size(o, f, (length, 1, 1))
        move(mark, f, X + H * length, Y, 0.063)
    if variant == "angle":
        # Rotate a light ray around the tip of the pole to match both shadow lengths.
        beam = Art()
        for j in range(-10, 31):
            beam.stem((j * 0.18, 0, 0), (j * 0.18 + 0.10, 0, 0), 0.011, "de6236", n=5)
        beam.dot(-1.84, 0, 0, 0.395, "f49526", 48)
        beam.dot(-1.84, -0.018, 0, 0.318, "ffdc54", 48)
        ray = beam.bake("Sun elevation", (X, Y - 0.035, H))
        for f in range(1, N + 1, 2):
            sc.frame_set(f)
            rot(ray, f, y=math.degrees(atan2(1, o.scale.x)))
        sc.frame_set(1)


def astro(a, recap=False):
    # Apparent annual motion on the ecliptic, the reference direction here is Lichun.
    cam(0, 0, 10, 0, 0, 1)
    a.flat([(-23, -22), (23, -22), (23, 22), (-23, 22)], 8, "163641")
    for j in range(280):
        x = rnd(-7.7, 7.7)
        z = rnd(-4.2, 4.2)
        a.dot(x, 4, z, rnd(0.004, 0.022), pick(["6b9992", "ffecb6", "356267"]), 7)
    X = -1.62
    Z = 0.14
    for j in range(10):
        a.dot(X, 0.14 - j * 0.01, Z, 0.97 - j * 0.025, mix("163641", "346e72", j / 10), 72)
    a.dot(X, 0.01, Z, 0.684, "64afbb", 72)
    for pt in [
        [
            (-0.63, 0.14),
            (-0.54, 0.35),
            (-0.24, 0.56),
            (-0.13, 0.5),
            (-0.21, 0.38),
            (-0.12, 0.24),
            (-0.33, 0.14),
            (-0.27, -0.03),
            (-0.42, -0.15),
        ],
        [(-0.36, -0.11), (-0.19, -0.12), (0.0, -0.24), (-0.17, -0.41), (-0.18, -0.54), (-0.32, -0.36)],
        [
            (-0.01, 0.31),
            (0.2, 0.57),
            (0.37, 0.48),
            (0.565, 0.295),
            (0.6, 0.16),
            (0.36, 0.21),
            (0.29, 0.03),
            (0.12, 0.14),
            (0.04, 0.02),
            (-0.11, 0.14),
        ],
        [(-0.03, 0.01), (0.13, 0.05), (0.29, -0.1), (0.11, -0.42), (0.03, -0.27), (-0.16, -0.15)],
        [(0.38, -0.26), (0.49, -0.21), (0.53, -0.34), (0.36, -0.44), (0.28, -0.34)],
    ]:
        a.flat([(X + x, Z + z) for x, z in pt], -0.005, "d3d690")
    for r in [1.52, 1.94]:
        for j in range(144):
            c = "608581"
            a.stem(
                (X + r * cos(j * tau / 144), 0, Z + r * sin(j * tau / 144)),
                (X + r * cos((j + 1) * tau / 144), 0, Z + r * sin((j + 1) * tau / 144)),
                0.007,
                c,
                n=3,
            )

    def po(t, rad):
        return (X + rad * sin(t), -0.035, Z + rad * cos(t))

    for i in range(24):
        c = ["8ad7aa", "ffd273", "fc8b52", "90c7e2"][i // 6]
        a1 = Art()
        for j in range(6):
            t = (j + 0.16) * pi / 72
            a1.stem(
                (1.73 * sin(t), 0, 1.73 * cos(t)),
                (1.73 * sin(t + 0.032), 0, 1.73 * cos(t + 0.032)),
                0.025,
                c,
                n=4,
            )
        a1.stem((0, 0, 1.60), (0, 0, 1.92 if i % 6 == 0 else 1.84), 0.011, c, n=4)
        a1.dot(0, -0.035, 1.73, 0.067 if i % 6 == 0 else 0.043, c)
        o = a1.bake("Sector %02d" % (i + 1), (X, -0.055, Z))
        o.rotation_euler[1] = i * pi / 12
        if not recap:
            size(o, 101 + i * 2, 0.0001)
            size(o, 110 + i * 2, 1)
    a2 = Art()
    a2.dot(0, 0, 1.73, 0.237, "f47931", 42)
    a2.dot(0, -0.035, 1.73, 0.184, "ffdf78", 42)
    for i in range(12):
        t = tau * i / 12
        a2.stem(
            (0.27 * cos(t), 0, 1.73 + 0.27 * sin(t)),
            (0.331 * cos(t), 0, 1.73 + 0.331 * sin(t)),
            0.012,
            "ffbc60",
            n=4,
        )
    o = a2.bake("Sun | longitude", (X, -0.13, Z))
    if not recap:
        for i in range(49):
            t = tau * i / 48
            rot(o, 2 + i * 2, y=i * 7.5)
            if i == 48:
                break
            trail = Art()
            for j in range(3):
                u = t + tau * j / 144
                trail.stem(po(u, 1.73), po(u + tau / 144, 1.73), 0.012, "e6c68f", n=4)
            dot = trail.bake("Annual path")
            size(dot, 1 + i * 2, 0)
            size(dot, 2 + i * 2, 1)
        rot(o, 167, y=360)
        rot(o, 192, y=375)
        rot(o, N, y=375)
        p = Art()
        p.flat([(0, 0), (0, 1.54), (0.399, 1.489)], 0, "81522c")
        o = p.bake("15 degrees", (X, 0.018, Z))
        size(o, 168, 0)
        size(o, 191, 1)
    else:
        rot(o, 1, y=277)
        rot(o, 62, y=301)
        rot(o, N, y=301)
        # A sun and passing cloud over the town, separate from the annual dial.
        a.dot(2.4, 0, 0.7, 0.63, "ffb23a", 64)
        cloud = Art()
        for x, z, w in [(-0.65, 0, 0.41), (-0.26, 0.23, 0.5), (0.24, 0.1, 0.56), (0.64, -0.075, 0.32)]:
            cloud.dot(x, 0, z, w, "f9edcf", 42)
        cloud.oval(0, 0, -0.19, 0.926, 0.22, "f9edcf")
        o = cloud.bake("Local weather")
        move(o, 1, 1.22, -0.2, 0.09)
        move(o, 72, 2.14, -0.2, 0.09)
        move(o, N, 2.85, -0.2, 0.09)


def equal(a):
    from performance import hare

    cam(0, 1.3, 10, 0, 0.0, 1)
    for side, c in [(-1, "ffdc93"), (1, "264654")]:
        a.flat([(0, -7), (side * 22, -7), (side * 22, 12), (0, 12)], 8, c)
        for j in range(23):
            x = side * rnd(0.3, 7)
            z = rnd(1, 5.8)
            if side == 1:
                a.dot(x, 4, z, rnd(0.009, 0.032), "ffebc0", 6)
            else:
                a.oval(x - 0.76, 4, z, rnd(0.1, 0.92), rnd(0.016, 0.075), "ffeebe")
        part = Art()
        part.dot(0, 0, 0, 0.63, "f57e36" if side == -1 else "ffedb9", 54)
        if side == 1:
            part.dot(-0.242, -0.019, 0.183, 0.57, "264654", 54)
        else:
            for j in range(14):
                ang = tau * j / 14
                part.stem(
                    (0.77 * cos(ang), 0, 0.77 * sin(ang)),
                    (0.92 * cos(ang), 0, 0.92 * sin(ang)),
                    0.025,
                    "f57e36",
                    n=4,
                )
        o = part.bake("Sun / Moon", (side * 2.46, 0.6, 2.22))
        pop(o, 1 if side == -1 else 8, 22)
        for j in range(2):
            c1 = (["e4a854", "bd623d"] if side < 0 else ["386473", "214154"])[j]
            a.flat(
                [
                    (
                        abs(k * 0.12) * side,
                        -0.02 + 0.4 * sin(0.11 * k + j) + 0.16 * cos(0.26 * k) - j * 0.46,
                    )
                    for k in range(80)
                ]
                + [(side * 11, -4), (0, -4)],
                2 - j,
                c1,
            )
    a.box(0, 0, -1.5, 16, 6, 1.5, "193f42")
    hare(0, -0.45, 0.885)


def sprout(a, x, y, h, c):
    a.stem((x, y, 0), (x, y, h), 0.021 * h, c, 0.009 * h, 5)
    for t in [1, -1]:
        a.oval(
            x + t * 0.187 * h,
            y - 0.01,
            h * (0.88 + 0.124 * t),
            0.283 * h,
            0.089 * h,
            c if t == -1 else mix(c, "facf55", 0.27),
            0.66 * t,
            n=16,
        )


def wheat(a, focus=False):
    for j in range(160 if focus else 41):
        x = rnd(-8, 8)
        y = rnd(0.89, 4.67)
        h = rnd(0.77, 1.48)
        u = rnd(-0.25, 0.25)
        c = pick(["cc8a32", "d59931", "e8af41", "f9cb61"])
        a.stem((x, y, 0), (x + u, y, h), 0.013, c, n=4)
        for n in range(5):
            a.oval(
                x + u + 0.046 * (-1) ** n, y, h - 0.08 * n, 0.111, 0.042, c, 1.56 - (-1) ** n * 0.62, n=8
            )
    if focus:
        b = Art()
        b.stem((0, 0, 0), (0.32, 0, 2.89), 0.042, "9e6c22", 0.022, n=7)
        for q in [-1, 1]:
            b.oval(0.126 + q * 0.337, 0, 0.89, 0.531, 0.101, "b28a31", q * 0.83)
        stem = b.bake("Wheat | swaying", (1, -0.46, 0))
        for j in range(8):
            rot(stem, j * N / 7, y=-4 + 4 * sin(1.12 * j))
        for j in range(13):
            b = Art()
            side = (-1) ** j
            theta = pi / 2 - side * 0.555
            b.oval(0, 0, 0, 0.253, 0.116, "995820", theta)
            b.oval(0, -0.01, 0, 0.232, 0.097, "f0aa28", theta)
            b.oval(-0.026, -0.02, 0.02, 0.171, 0.04, "ffdd67", theta)
            b.stem((0.105 * side, 0, 0.169), (0.18 * side, 0, 0.51), 0.013, "c6872b", 0.004, 4)
            o = b.bake(
                "Grain %02d" % j, (0.151 + j * 0.014 + side * 0.131, -0.114, 1.3 + 0.138 * j), stem
            )
            size(o, 1, (0.38, 0.6, 0.89))
            size(o, 86 + j * 2, (0.38, 0.6, 0.89))
            size(o, 119 + j * 2, (1, 1, 1))


def pond(a, rice):
    from critters import dragonfly

    a.box(0, 0, -0.255, 28, 19, 0.255, "7fbbaa")
    for i in range(97):
        x, y = rnd(-8, 8), rnd(-3, 6)
        a.oval(
            x, y, 0.013, rnd(0.05, 0.71), 0.032, pick(["fff1ba", "53968a", "a5d6b1"]), n=8, ground=True
        )
    for i in range(5):
        x = rnd(-4, 4)
        y = rnd(-1, 0.7)
        b = Art()
        for j in range(44):
            u = tau * j / 44
            v = u + tau / 44
            b.stem((cos(u), sin(u), 0), (cos(v), sin(v), 0), 0.016, "f0efbd", n=4)
        o = b.bake("Ripple", (x, y, 0.023))
        size(o, i * 7, 0.02)
        size(o, N, 0.93)
    if rice:
        for j in range(8):
            b = Art()
            for k in range(12):
                x = -6 + k * 1.09 + 0.19 * j
                for i in range(-2, 3):
                    b.flat(
                        [(x - 0.05, 0), (x + i * 0.137, 0.76 - 0.15 * abs(i)), (x + 0.05, 0)],
                        0,
                        pick(["42804d", "619246", "9baa38"]),
                    )
            o = b.bake("Rice seedlings", (0.1, 3.54 - j * 0.87, 0))
            size(o, 29 + j * 4, 0.01)
            size(o, 44 + j * 4, 1)
    else:
        for j in range(49):
            x, y = rnd(-6, 6), rnd(-2.44, 5)
            r = rnd(0.22, 0.8)
            c = pick(["447957", "478c67", "598d56", "356655"])
            a.oval(x, y, 0.035 + j * 0.001, r, r * 0.81, c, n=18, ground=True)
            if j % 7 == 0:
                h = rnd(0.37, 1.07)
                a.stem((x, y, 0), (x, y, h), 0.019, "2e6855", n=6)
                for k in range(-2, 3):
                    a.oval(
                        x + k * 0.091,
                        y - 0.02 * k,
                        h,
                        0.098,
                        0.241,
                        pick(["ffaf94", "f78076", "ffe5c5"]),
                        -0.43 * k,
                        n=14,
                    )
        dragonfly()


def macro(a, frost):
    # Fresh blade and condensate; frost crystals grow directly on a cold leaf.
    cam(0, 1.21, 6.4, 4, 0.52, 0.91, -1)
    landscape(a, False)
    for j in range(56):
        x = rnd(-6, 6)
        z = rnd(-0.3, 3.87)
        c = pick([mid, near, mix(near, light, 0.28), leaf])
        r = rnd(0.08, 0.72)
        a.dot(x, rnd(1.1, 4.1), z, r, c)
    for j in range(28):
        x = rnd(-5, 4)
        a.oval(
            x,
            0.5,
            0.149,
            rnd(0.08, 0.21),
            rnd(0.52, 1.84),
            pick(["527c56", "365e57", "255051"] if not frost else ["518088", "396e7c", "2c575c"]),
            rnd(-0.8, 0.8),
        )

    def blade(t):
        return (-3.6 + 5.16 * t, 1.38 - 0.86 * (1 - t) ** 2 + 0.68 * t)

    for j in range(60):
        u = j / 60
        v = (j + 1) / 60

        def pt(t, h):
            x, z = blade(t)
            return (x, z - h * sin(pi * t) * 0.91)

        for i, c in enumerate(
            (["a9bf53", "618539", "446636"] if not frost else ["77afa3", "3a817c", "2d6266"])
        ):
            a.flat(
                [pt(u, i * 0.32), pt(u, (i + 1) * 0.32), pt(v, (i + 1) * 0.32), pt(v, i * 0.32)],
                -0.46,
                c,
            )
        if j % 2 == 1 and j < 55:
            a.stem(
                (pt(u, 0)[0], -0.48, pt(u, 0)[1]),
                (pt(v, 0.46)[0] - 0.27, -0.48, pt(v, 0.46)[1]),
                0.007,
                "94aa70",
                n=3,
            )
    if not frost:
        for j, t in enumerate([0.45, 0.66, 0.927]):
            b = Art()
            r = [0.093, 0.16, 0.303][j]
            x, z = blade(t)
            b.dot(0, 0, 0, r, "f5ffef", 48)
            b.dot(0, -0.008, 0, r * 0.92, "80c1b4", 48)
            b.oval(0, -0.018, -0.17 * r, 0.83 * r, 0.627 * r, "c1edcf", n=32)
            b.oval(-0.39 * r, -0.03, 0.36 * r, 0.285 * r, 0.168 * r, "ffffff", 0.62)
            b.dot(0.45 * r, -0.03, -0.25 * r, 0.106 * r, "ffffff")
            o = b.bake("Morning dew", (x, -0.52, z + r * 0.89))
            size(o, 1, 0.08)
            size(o, 38 + j * 10, 1)
    else:
        for j in range(37):
            b = Art()
            r = rnd(0.048, 0.197)
            x, z = blade(0.19 + j * 0.022)
            for k in range(6):
                t = tau * k / 6 + 0.25

                def pt(u, v):
                    return (r * (u * cos(t) - v * sin(t)), 0, r * (u * sin(t) + v * cos(t)))

                b.stem(pt(0, 0), pt(1, 0), 0.008, "fffff3", n=3)
                for d in [-1, 1]:
                    b.stem(pt(0.5, 0), pt(0.8, 0.226 * d), 0.006, "f9fffa", n=3)
            o = b.bake("Frost", (x, -0.63, z))
            size(o, 24 + j * 1.44, 0.001)
            size(o, 46 + j * 1.44, 1)
    for i in range(33):
        x = rnd(-4, 4)
        a.dot(x, -0.05, rnd(0.4, 3.3), rnd(0.012, 0.043), "fff5c6")


def build(scene, row, index, height=None):
    # Bind the current shot before loading the character/prop functions.
    global sc, N, name, shadow, jump_height
    from critters import insects, birds
    from nature import breeze
    from performance import hare

    sc = scene
    cut = row
    jump_height = height
    name = row["name"]
    N = row["end"] - row["start"]
    # Shot seeds must match whether rendered alone or from the complete edit.
    R.seed(
        {
            "pole": 14,
            "wonder": 14,
            "short": 14,
            "long": 14,
            "outro": 14,
            "angle": 14,
            "clear": 19,
            "snow": 19,
        }.get(name, 44 + index)
    )
    shadow = "aa8564"
    if name in ("equal", "equal2"):
        palette(row["scene"])
    setup(sc, N)
    a = Art()
    if name in ("pole", "wonder", "angle", "short", "long", "outro", "lamp"):
        palette(
            {
                "pole": "court",
                "wonder": "court",
                "angle": "court",
                "short": "summer",
                "long": "winter",
                "outro": "spring",
                "lamp": "spring",
            }[name]
        )
        close = name == "wonder"
        if close:
            cam(-2.03, 1.40, 5.14, 9, 0.20, 0.90, 2)
        elif name == "angle":
            cam(-0.30, 1.68, 10.7, 7, 0.24, 0.969, -1)
        elif name == "lamp":
            cam(0, 1.15, 9.9, 14, 0.8, 0.92, 6)
        elif name == "outro":
            cam(-0.83, 1.28, 8.3, 10, 0.2, 1.27, -5)
        else:
            cam(-0.1, 1.0, 10, 16, 0.37, 0.95, -7)
        if name == "lamp":
            landscape(a)
            tree(a, -4, 1.7, 1.2)
            tree(a, 5, 2, 1)
            house(a, 1.5, 6, 1.05)
            for j in range(9):
                a.box(-8 + j * 2, -0.56, 0.003, 1.98, 3.3, 0.01, "e7cfa4")
            birds()
        else:
            yard(a, name == "long")
        pole(a, name)
        hare(-2.68, -0.20, 1.15, hat=name == "short")
        if name in ("pole", "wonder"):
            breeze("maple", 7)
        if name in ("outro", "lamp"):
            breeze("petal", 15)
    elif name in ("wheel", "almanac"):
        astro(a, name == "almanac")
    elif name in ("equal", "equal2"):
        equal(a)
    elif name in ("dewdrop", "frost"):
        palette("winter" if name == "frost" else "spring")
        macro(a, name == "frost")
    else:
        pal = cut["scene"]
        if name == "clear":
            pal = "court"
        palette(pal)
        if name == "bug":
            cam(0, 0.98, 5.6, 10, 0.26, 0.924, -5)
        elif name == "rain":
            cam(0, 1, 7.26, 12, -0.42, 0.92, 5)
        elif name == "wheat":
            cam(0.14, 1.40, 8.42, 7, 0.19, 0.92, -5)
        elif name == "heat":
            cam(0, 1.14, 9.8, 10, 1.1, 0.85, -7)
        elif name == "bud":
            cam(0.03, 1.41, 7.1, 6, 0.48, 0.91, 0)
        elif name == "rice":
            cam(0.05, 1.0, 10.4, 21, 1.17, 0.89, 8)
        elif name in ("snow", "clear"):
            cam(0.2, 1.21, 10.8, 9, 0.26, 0.96, -1)
        else:
            cam(0, 1.26, 10, 9, -0.91, 0.89, 4)
        landscape(a, name not in ("rain", "snow"), name not in ("heat", "rice"))
        house(a, 3.89, 5.63, 1.06, name == "snow")
        if name not in ("heat", "rice", "bug"):
            tree(a, -4.1, 2, 1.26, 1, name == "bud")
        if name not in ("wheat", "rain", "bug", "bud"):
            tree(a, 5.26, 2.62, 1.16, -1)
        if name in ("blossom", "maple", "snow", "clear"):
            hare(-1.48, 0.074, 1.24)
            for side in (-1, 1):
                foliage(a, side)
            if name == "blossom":
                tree(a, 2.97, 0.06, 1.34, -1, True)
                breeze("petal", 43)
                for i in range(14):
                    b = Art()
                    flower(b, 0, 0, 0, rnd(0.083, 0.204), pick(["f88776", "ffbec2", "fff3e9"]))
                    o = b.bake("Peach blossom", (rnd(1.3, 3.77), -0.69, rnd(1.8, 3.53)))
                    pop(o, 3 * i, 22)
            if name == "maple":
                breeze("maple", 36)
                birds()
            if name == "snow":
                breeze("snow", 154)
            if name == "clear":
                birds()
        if name == "bug":
            hare(-1.16, 0.12, 0.997)
            insects()
            for j in range(24):
                x = rnd(-2.9, 2.9)
                if abs(x) > 0.39:
                    sprout(a, x, rnd(0.73, 1.24), rnd(0.28, 0.94), pick(["619851", "4c7641", "9fbb42"]))
            for k in [-1, 1]:
                flower(a, k * 2.14, -1.18, 0.35, 0.23, "fff3b3")
        if name == "rain":
            hare(-1.77, 0, 1.02, hat=True)
            for j in range(7):
                b = Art()
                sprout(b, 0, 0, rnd(0.85, 1.67), "47834b")
                o = b.bake("Growing shoots", (-0.41 + j * 0.566, rnd(-0.66, 0.37), 0))
                size(o, 1, 0.14)
                size(o, N - 28 + j * 4, 1)
            breeze("rain", 380)
        if name == "wheat":
            wheat(a, True)
            hare(-1.38, -0.46, 1.13, hat=True)
        if name in ("heat", "rice"):
            pond(a, name == "rice")
            birds()
            if name == "rice":
                a.box(0, 5.3, 0.014, 24, 3, 0.12, "bcc468")
                for j in range(6):
                    b = Art()
                    for q in range(14):
                        x = -7 + q * 0.37 + 2.45 * j / 3
                        h = rnd(0.79, 1.14)
                        b.stem((x, 0, 0), (x + 0.11, 0, h), 0.013, "c28a39", n=4)
                        for r in range(5):
                            b.oval(
                                x + 0.09 + 0.043 * (-1) ** r,
                                0,
                                h - 0.068 * r,
                                0.105,
                                0.05,
                                "f5b62e",
                                1.5 - 0.45 * (-1) ** r,
                                n=8,
                            )
                    o = b.bake("Harvested wheat", (0, 3.97 + j * 0.08, 0.14))
                    size(o, 10 + j * 5, (1, 1, 1))
                    size(o, 24 + j * 5, (1, 1, 0.16))
            else:
                a.oval(-2, 0.1, 0.129, 1.39, 0.814, "466a4a", ground=True)
                hare(-2, 0, 1.05, hat=True)
        if name == "bud":
            hare(-1.73, 0, 1.12)
            a.stem((4, -0.76, 0.61), (0.34, -0.76, 2.21), 0.12, "563f42", 0.027)
            a.stem((1.62, -0.76, 1.66), (1.0, -0.76, 2.78), 0.066, "563f42", 0.018)
            for i in range(12):
                b = Art()
                flower(b, 0, 0, 0, rnd(0.13, 0.244), pick(["d83d35", "fa7757", "e15252"]))
                if i < 8:
                    x = 0.4 + i * 0.353
                    z = 2.2 - 0.15 * i
                else:
                    x = 1.59 - (i - 8) * 0.183
                    z = 1.85 + (i - 8) * 0.287
                o = b.bake("Plum | bud", (x, -0.91, z + 0.11 * (-1) ** i))
                pop(o, 13 + i * 4, 26)
            breeze("petal", 24)
    a.bake("Landscape | " + name)
    for q in cut["cues"]:
        sc.timeline_markers.new(q["text"], frame=max(q["start"] + 1, 1))
    animate_details()
    sc.frame_set(1)


def animate_details():
    if name in ["wheel", "almanac"]:
        # Moving rays and edge glints are children of the marker on the sky circle.
        sun = next(o for o in sc.objects if o.name.startswith("Sun | longitude"))
        a = Art()
        for j in range(12):
            ang = (j + 0.5) * tau / 12
            a.flat(
                [
                    (0.26 * cos(ang - 0.042), 0.26 * sin(ang - 0.042)),
                    (0.345 * cos(ang), 0.345 * sin(ang)),
                    (0.26 * cos(ang + 0.042), 0.26 * sin(ang + 0.042)),
                ],
                0,
                "fbae38",
            )
        o = a.bake("Sun | turning rays", (0, -0.042, 1.73), sun)
        for f in range(1, N + 1):
            rot(o, f, y=f * 1.55)
            size(o, f, 1 + 0.084 * sin(0.168 * f))
        for i in range(3):
            b = Art()
            for j in range(25):
                x, z = R.uniform(-6, 6), R.uniform(-3, 3)
                if abs(x + 1.62) < 2.1 or (x > 0 and abs(z) < 1.6):
                    continue
                r = R.uniform(0.014, 0.049)
                b.oval(x, 1, z, r * 0.23, r, "edcf9e", n=6)
                b.oval(x, 0.99, z, r, 0.22 * r, "edcf9e", n=6)
            group = b.bake("Parallax | stars")
            for f in range(1, N + 1, 2):
                move(group, f, 0, (0.51 + 0.1 * i) * sin(0.041 * f + i * 2.12), 0)
    if name == "dewdrop":
        beads = [o for o in sc.objects if o.name.startswith("Morning dew")]
        for j, d in enumerate(beads):
            r = [0.093, 0.16, 0.303][j]
            u = [0.45, 0.66, 0.927][j]
            d.animation_data_clear()
            b = Art()
            for a in range(4):
                ang = a * pi * 0.5
                b.flat(
                    [
                        (-0.024 * sin(ang), 0.024 * cos(ang)),
                        (0.158 * cos(ang), 0.158 * sin(ang)),
                        (0.024 * sin(ang), -0.024 * cos(ang)),
                    ],
                    0,
                    "fffefa",
                )
            star = b.bake("Sunlight in dew")
            for f in range(1, N + 1):
                p = min(1, max(0, (f - 1) / (36 + 9 * j)))
                v = 0.06 + 0.94 * p * p * (3 - 2 * p)
                t = u + (0.052 if j == 2 else 0.019) * (p - 1) + 0.003 * sin(0.18 * f + j)
                x, z = -3.6 + 5.16 * t, 1.38 - 0.86 * (1 - t) ** 2 + 0.68 * t
                dz = 0.085 * sin(0.45 * f + j) * v
                move(d, f, x, -0.52, z + r * v * (0.84 + dz))
                size(d, f, (v * (1 - dz), v, v * (1 + dz)))
                move(star, f, x - 0.36 * v * r, -0.57, z + r * v * (1.24 + dz))
                size(star, f, (r / 0.3) * max(0.0001, 1 - abs(f - 33 - j * 15) / 7) ** 2)
    if name == "frost":
        for j, o in enumerate(list(q for q in sc.objects if q.name.startswith("Frost"))):
            a = Art()
            for k in range(3):
                t = k * 1.02 + 0.38
                a.stem(
                    (-0.049 * cos(t), 0, -0.049 * sin(t)),
                    (0.049 * cos(t), 0, 0.049 * sin(t)),
                    0.005,
                    "ffffff",
                    n=3,
                )
            g = a.bake("Cold glint", tuple(o.location + Vector((0.018, -0.055, 0.068))))
            t = 40 + j * 1.62 + sin(j * 2.68) * 7
            for df, q in [(-7, 0), (0, 1.39), (8, 0)]:
                size(g, t + df, q)
                rot(g, t + df, y=df * 2.24)
    if name == "rain" or name == "rice":
        for i, o in enumerate(
            q for q in sc.objects if q.name.startswith(("Growing shoots", "Rice seedlings"))
        ):
            for f in range(1, N + 1, 2):
                rot(
                    o,
                    f,
                    y=(5.2 if name == "rain" else 2.6) * sin(f * 0.15 + i * 0.51)
                    + 1.8 * cos(f * 0.33 + i * 0.71),
                )
    if name == "wheat":
        for j, o in enumerate(q for q in sc.objects if q.name.startswith("Grain ")):
            for f in range(1, N + 1, 2):
                rot(
                    o,
                    f,
                    y=(-1) ** j * (0.7 * sin(f * 0.18) + 11 * max(0, min(1, (f - 79 - 2 * j) / 33))),
                )
