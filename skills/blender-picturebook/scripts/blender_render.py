"""Blender-side project builder. Use recreate.py as the command-line entry point."""

import json
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

B, C = bpy.data, bpy.context


def make_edit(cuts):
    from picturebook import setup

    C.workspace.use_scene_time_sync = False
    edit = B.scenes.get("Edit") or C.scene
    C.window.scene = edit
    edit.sequence_editor_clear()
    edit.name = "Edit"
    setup(edit, cuts[-1]["end"] - cuts[0]["start"])
    for scene in list(B.scenes):
        if scene != edit:
            B.scenes.remove(scene)
    # Factory Storyboarding includes three placeholder GP drawings and cameras.
    for obj in list(B.objects):
        B.objects.remove(obj, do_unlink=True)
    B.orphans_purge(do_recursive=True)
    edit.timeline_markers.clear()
    edit.sequence_editor_create()
    edit.render.use_sequencer = True
    edit.render.filepath = "//frames/####"
    return edit


def overlays(edit, job):
    base = job["cuts"][0]["start"]
    strips = edit.sequence_editor.strips
    if job["audio"]:
        audio = strips.new_sound("Local soundtrack", job["audio"], 2, 1)
        audio.sound.pack()
    for item in job["labels"]:
        path = Path(job["out"]) / item["file"]
        st = strips.new_image(item["label"], str(path), 4, item["start"] + 1 - base)
        st.duration = item["end"] - item["start"]
        st.blend_type = "ALPHA_OVER"
    if job["font"]:
        font = B.fonts.load(job["font"])
        for cut in job["cuts"]:
            for cue in cut["cues"]:
                text = cue["text"].rstrip("\uff0c\u3002")
                tx = strips.new_effect(
                    name=text,
                    type="TEXT",
                    channel=5,
                    frame_start=cut["start"] + cue["start"] + 1 - base,
                    length=cue["end"] - cue["start"],
                )
                tx.text = text
                tx.font = font
                tx.font_size = 49
                tx.location = (0.5, 0.074)
                tx.use_shadow = True
                tx.use_outline = True
                tx.outline_width = 0.067
                tx.outline_color = (0.023, 0.042, 0.044, 1)
                tx.color = (1, 0.97, 0.86, 1)


def layout(edit):
    for ws in B.workspaces:
        if hasattr(ws, "sequencer_scene") and ("story" in ws.name.lower() or "board" in ws.name.lower()):
            ws.sequencer_scene = edit
            ws.use_scene_time_sync = True
    for screen in B.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.region_3d.view_perspective = "CAMERA"
            space.shading.type = "SOLID"
            space.shading.light = "FLAT"
            space.shading.color_type = "MATERIAL"
            space.shading.show_specular_highlight = False


def main(job):
    from picturebook import build

    cuts = job["cuts"]
    folder = Path(job["out"])
    edit = make_edit(cuts)
    shots = []
    for cut in cuts:
        index = cut["index"]
        scene = B.scenes.new(f"{index + 1:02d} | {cut['name']}")
        C.window.scene = scene
        print(f"Building {scene.name} ({cut['end'] - cut['start']} frames)", flush=True)
        build(scene, cut, index, job["jump_height"])
        scene.render.filepath = f"//{cut['name']}/####"
        shots.append(scene)
    C.window.scene = edit
    # timeline.json 是从 0 开始、右端不含的区间。单镜先减去原片起点，再转成 Blender 的 1 起始帧。
    for scene, cut in zip(shots, cuts):
        start = cut["start"] + 1 - cuts[0]["start"]
        strip = edit.sequence_editor.strips.new_scene(scene.name, scene, 1, start)
        strip.scene_input = "CAMERA"
        seasons = ["intro", "orbit", "spring", "summer", "autumn", "winter", "return"]
        strip.color_tag = f"COLOR_0{1 + seasons.index(cut['scene'])}"
        edit.timeline_markers.new(scene.name, frame=start)
        if strip.duration != cut["end"] - cut["start"]:
            raise ValueError(f"Wrong strip length in {scene.name}")
    overlays(edit, job)
    layout(edit)
    edit.frame_set(1)
    edit["Note"] = "Yue is drawn at 24 fps. See Edit for the assembled timeline."
    C.preferences.filepaths.save_version = 0
    C.window.scene = shots[0]
    shots[0].frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / (job["stem"] + ".blend")), compress=True)
    if job["project_only"]:
        return

    C.workspace.use_scene_time_sync = False
    target = edit if len(shots) > 1 or job["font"] or job["labels"] else shots[0]
    C.window.scene = target
    target.render.filepath = str(folder / "frames" / "####")
    bpy.ops.render.render(animation=True, scene=target.name)


if __name__ == "__main__":
    main(json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8")))
