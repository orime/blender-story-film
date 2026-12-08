"""Run inside Blender: create and render an editable scene per shot."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import procedural as p


def load_custom(path):
    if not path:
        return None
    path = Path(path).resolve()
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("story_custom", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.build_shot


def camera(scene, shot, start, end):
    d = bpy.data.cameras.new("Cinematic camera")
    d.lens = shot.get("lens", 38)
    ob = bpy.data.objects.new(d.name, d)
    scene.collection.objects.link(ob)
    scene.camera = ob
    for j, frame in enumerate((start, end)):
        ob.location = Vector(shot["camera"][j])
        ob.rotation_euler = (Vector(shot["target"][j]) - ob.location).to_track_quat('-Z','Y').to_euler()
        ob.keyframe_insert(data_path='location', frame=frame)
        ob.keyframe_insert(data_path='rotation_euler', frame=frame)


def build(out, custom):
    plan = json.loads((out / "render-plan.json").read_text(encoding='utf-8'))
    initial = bpy.context.scene
    scenes = []
    for shot in plan["shots"]:
        scene = bpy.data.scenes.new(shot["id"])
        bpy.context.window.scene = scene
        scene.render.fps = plan["fps"]
        scene.render.resolution_x = plan["width"]
        scene.render.resolution_y = plan["height"]
        scene.render.resolution_percentage = 100
        if plan["engine"] == "cycles":
            scene.render.engine = "CYCLES"
            scene.cycles.device = 'CPU'
            scene.cycles.samples = 4 if plan["preview"] else 32
            # Some Linux builds omit OpenImageDenoise; keep the default portable.
            scene.cycles.use_denoising = False
        else:
            try:
                scene.render.engine = "BLENDER_EEVEE"
            except TypeError:
                scene.render.engine = "BLENDER_EEVEE_NEXT"  # Blender 4.3/4.4
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGB"
        scene.render.image_settings.color_depth = "8"
        scene.render.film_transparent = False
        scene.render.use_file_extension = True
        scene.render.filepath = "//frames/######"
        scene.view_settings.view_transform = "AgX"
        start, end = shot["frame_start"], shot["frame_end"]
        scene.frame_start, scene.frame_end = start, end
        if not custom or not custom(scene, shot, start, end, p):
            p.build_shot(scene, shot, start, end)
        camera(scene, shot, start, end)
        scene.frame_set(start)
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == "VIEW_3D":
                    area.spaces.active.region_3d.view_perspective = "CAMERA"
        scenes.append(scene)
    bpy.context.window.scene = scenes[0]
    bpy.data.scenes.remove(initial)
    for ob in list(bpy.data.objects):
        if not ob.users_scene:
            bpy.data.objects.remove(ob)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "story.blend"))
    (out / "frames").mkdir(exist_ok=True)
    for scene in scenes:
        bpy.context.window.scene = scene
        scene.render.filepath = str(out / "frames" / "######")
        bpy.ops.render.render(animation=True, scene=scene.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("custom", nargs="?")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    build(args.output.resolve(), load_custom(args.custom))
