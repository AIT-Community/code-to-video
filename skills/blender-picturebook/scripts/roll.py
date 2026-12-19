"""Roll a marked wheel once without slipping. Run from system Python 3.10+.

python scripts/roll.py --out roll_demo --radius 1
The radius sets the Blender world scale. Framing follows the wheel so the
entire turn stays visible. Blender 5.3 includes the H.264 encoder.
"""

import argparse
from math import cos, pi, sin, tau
import os
from pathlib import Path
import shutil
import subprocess
import sys


FPS, FRAMES = 24, 192
BEGIN, END = 19, 163


def angle(frame):
    """A smooth start and stop, with a hold at each end."""
    u = min(1.0, max(0.0, (frame - BEGIN) / (END - BEGIN)))
    return tau * u * u * (3 - 2 * u)


def make_scene(radius):
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "One revolution"
    scene.unit_settings.system = "METRIC"
    scene.frame_start = 1
    scene.frame_end = FRAMES
    scene.frame_step = 1
    r = scene.render
    r.engine = "BLENDER_WORKBENCH"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
    r.fps, r.fps_base = FPS, 1.0
    r.film_transparent = False
    r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264"
    r.ffmpeg.audio_codec = "NONE"
    r.ffmpeg.ffmpeg_preset = "GOOD"
    r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"
    r.use_file_extension = False
    r.filepath = "//roll.mp4"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.display.render_aa = "8"
    sh = scene.display.shading
    sh.light, sh.color_type = "FLAT", "MATERIAL"
    sh.show_cavity = sh.show_shadows = sh.show_specular_highlight = False
    scene.world = bpy.data.worlds.new("Ivory sky")

    camera = bpy.data.cameras.new("Orthographic lens")
    camera.type = "ORTHO"
    camera.ortho_scale = (tau + 3.21) * radius
    camera.clip_start = 0.01 * radius
    camera.clip_end = 30 * radius
    scene.camera = bpy.data.objects.new("Front view", camera)
    scene.collection.objects.link(scene.camera)
    scene.camera.location = (0, 0.64 * radius, 10 * radius)

    # Model the whole diagram in units of R. Uniform scaling also keeps
    # the strokes, camera and ruler legible at other physical radii.
    stage = bpy.data.objects.new("Diagram | unit = radius", None)
    scene.collection.objects.link(stage)
    stage.scale = (radius,) * 3
    stage["radius_m"] = radius
    stage["distance_m"] = tau * radius
    wheel = bpy.data.objects.new("Wheel | clockwise", None)
    scene.collection.objects.link(wheel)
    wheel.parent = stage
    mats = {}
    ink, aqua, orange, paper, gold = "103E40", "168379", "F96B36", "FFF3D6", "FFC45D"
    bright, turf, red = "7AD7BB", "18534C", "F3412C"

    def block(name, vertices, faces, color, parent=stage):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)
        obj.parent = parent
        if color not in mats:
            mat = bpy.data.materials.new("#" + color)
            channels = [int(color[k : k + 2], 16) / 255 for k in (0, 2, 4)]
            mat.diffuse_color = [
                v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels
            ] + [1]
            mats[color] = mat
        mesh.materials.append(mats[color])
        return obj

    def rect(name, x, y, w, h, z, color, parent=stage):
        return block(
            name,
            [(x, y, z), (x + w, y, z), (x + w, y + h, z), (x, y + h, z)],
            [(0, 1, 2, 3)],
            color,
            parent,
        )

    def disc(name, x, y, size, z, color, parent=stage, ratio=1):
        count = 192 if size > 0.5 else 64
        angles = [tau * i / count for i in range(count)]
        return block(
            name,
            [(x + size * cos(t), y + size * ratio * sin(t), z) for t in angles],
            [tuple(range(count))],
            color,
            parent,
        )

    def rim(name, ro, ri, z, color):
        n = 240
        points = [(r * cos(i * tau / n), r * sin(i * tau / n), z) for i in range(n) for r in (ro, ri)]
        faces = [(i, (i + 2) % (2 * n), (i + 3) % (2 * n), i + 1) for i in range(0, 2 * n, 2)]
        return block(name, points, faces, color, wheel)

    rect("Warm paper", -5, -2.2, 10, 6, -0.20, paper)
    rect("Ground", -5, -2.2, 10, 2.2, -0.19, turf)
    rect("Horizon", -5, -0.044, 10, 0.044, -0.18, ink)
    shadow = disc("Contact shadow", 0, -0.052, 0.69, -0.15, ink, ratio=0.087)

    # Four equal arcs of the rim correspond to four intervals on the ground.
    for i in range(41):
        major = i % 10 == 0
        h = 0.142 if major else 0.059
        rect("Ruler", -pi + i * tau / 40 - 0.005, -0.385, 0.010, h, -0.13, paper if major else "619F89")
    rect("Guide", -pi, -0.48, tau, 0.012, -0.12, "619F89")
    rect("Start projection", -pi - 0.006, -0.47, 0.012, 0.47, -0.115, paper)
    disc("Start dot", -pi, -0.47, 0.056, -0.10, red)
    path = rect("Unrolled circumference", 0, -0.492, 1, 0.044, -0.09, red)
    path.location.x = -pi
    head = rect("Moving projection", -0.006, -0.47, 0.012, 0.47, -0.11, gold)
    dot = disc("Moving endpoint", 0, -0.47, 0.056, -0.08, red)

    rim("Outer edge", 1.0, 0.97, 0.01, ink)
    rim("Orange tread", 0.976, 0.895, 0.02, orange)
    rim("Rim highlight", 0.916, 0.894, 0.025, gold)
    rim("Deep teal felloe", 0.897, 0.754, 0.03, ink)
    rim("Enamel", 0.878, 0.781, 0.04, aqua)
    rim("Fine pinstripe", 0.812, 0.801, 0.045, bright)
    for i in range(8):
        a = tau * i / 8
        for text, width, y, z, color in [
            ("Spoke edge", 0.094, -0.047, 0.016, ink),
            ("Spoke", 0.062, -0.03, 0.020, aqua),
            ("Spoke glint", 0.012, 0.008, 0.022, bright),
        ]:
            bar = rect(text, 0, y, 0.77, width, z, color, wheel)
            bar.rotation_euler.z = a
        disc("Brass pin", 0.851 * cos(a), 0.851 * sin(a), 0.014, 0.05, gold, wheel)
    for r0, z, color in [
        (0.201, 0.06, ink),
        (0.177, 0.07, aqua),
        (0.132, 0.08, paper),
        (0.115, 0.09, gold),
        (0.059, 0.10, ink),
    ]:
        disc("Axle", 0, 0, r0, z, color, wheel)
    disc("Mark border", 0, -1, 0.105, 0.11, paper, wheel)
    mark = disc("Red mark", 0, 0, 0.080, 0.12, red, wheel)
    mark.location.y = -1

    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for f in range(1, FRAMES + 1):
        # Positive distance to the right needs clockwise (negative Z) rotation.
        # In world coordinates the parent supplies R, so x - x0 = R * theta.
        theta = angle(f)
        wheel.location = (-pi + theta, 1, 0)
        wheel.rotation_euler.z = -theta
        wheel.keyframe_insert("location", frame=f)
        wheel.keyframe_insert("rotation_euler", index=2, frame=f)
        for obj in (head, dot, shadow):
            obj.location.x = -pi + theta
            obj.keyframe_insert("location", index=0, frame=f)
        path.scale.x = theta
        path.keyframe_insert("scale", index=0, frame=f)

    for i, label in enumerate(["Start", "Quarter", "Half", "Three quarters", "One revolution"]):
        f = min(range(BEGIN, END + 1), key=lambda f: abs(angle(f) - tau * i / 4))
        scene.timeline_markers.new(label, frame=f)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_perspective = "CAMERA"
                space.shading.type = "SOLID"
                space.shading.light, space.shading.color_type = "FLAT", "MATERIAL"
                space.overlay.show_overlays = False
    scene.frame_set(1)
    return scene


def main():
    inside = "bpy" in sys.modules and "--" in sys.argv
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--blender", help="Path to Blender 5.3")
    parser.add_argument("--radius", type=float, default=1.0, help="Radius, in metres (0.1 to 100)")
    parser.add_argument("--project-only", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if inside else None)
    if not 0.1 <= args.radius <= 100:
        parser.error("--radius must be between 0.1 and 100")
    out = args.out.resolve()
    if inside:
        import bpy

        scene = make_scene(args.radius)
        bpy.ops.wm.save_as_mainfile(filepath=str(out / "roll.blend"))
        if not args.project_only:
            bpy.ops.render.render(animation=True, scene=scene.name)
        return

    installed = (
        Path(os.environ.get("ProgramFiles", "C:/Program Files"))
        / "Blender Foundation/Blender 5.3/blender.exe"
    )
    blender = shutil.which(args.blender or os.environ.get("BLENDER") or "blender")
    if not blender and not args.blender and installed.is_file():
        blender = str(installed)
    if not blender:
        parser.error("Specify the Blender 5.3 executable with --blender")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error("--out needs a new or empty directory")
    out.mkdir(parents=True, exist_ok=True)
    cmd = [blender, "--background", "--factory-startup"]
    if os.name == "nt":
        cmd.extend(["--gpu-backend", "opengl"])
    cmd.extend(
        [
            "--python-exit-code",
            "1",
            "-P",
            str(Path(__file__).resolve()),
            "--",
            "--out",
            str(out),
            "--radius",
            str(args.radius),
        ]
    )
    if args.project_only:
        cmd.append("--project-only")
    subprocess.run(cmd, check=True)
    for file in ["roll.blend"] if args.project_only else ["roll.blend", "roll.mp4"]:
        if not (out / file).is_file() or not (out / file).stat().st_size:
            raise RuntimeError(f"Missing {file}. Check Blender output above.")
    print(f"One turn, radius {args.radius:g} m, distance {tau * args.radius:.6f} m. Files in {out}")


if __name__ == "__main__":
    main()
