"""Read the editable scene and replay copy in Blender 4.3.2.
Run from the repository root using the command in Verification.md. No network or external packages.
"""
from pathlib import Path
from math import atan2, degrees, hypot
import csv
import bpy

root = Path(__file__).resolve().parent / "MILE51"
master = root / "01_project/MILE51.blend"
bake = root / "03_cache/SH01/MILE51_Baked.blend"
with (bake.parent / "Controller_Transforms.csv").open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 240 * 14
frames = range(1, 241)
assets = {"MESH", "CURVE", "FONT", "CAMERA", "LIGHT"}

def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    assert not bpy.data.libraries
    assert not list(bpy.utils.blend_paths(absolute=False, packed=False, local=True))
    assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, 240, 24)
    r = scene.render
    assert (r.resolution_x, r.resolution_y, r.resolution_percentage) == (1280, 720, 100)
    assert (r.image_settings.file_format, r.image_settings.color_depth) == ("PNG", "16")
    assert r.engine == "CYCLES" and scene.cycles.samples == 5
    assert scene.camera.data.lens == 50 and not scene.rigidbody_world
    assert len(scene.objects) == 368 and len(bpy.data.materials) == 15
    assert r.filepath == "//../04_render/SH01/SH01_" if path == master else bool(r.filepath)
    assert scene.view_settings.view_transform == "AgX" and scene.cycles.use_denoising
    assert scene.cycles.denoiser == "OPENIMAGEDENOISE"
    rig = scene.objects["RIG • MILE"]
    assert set(rig.data.bones.keys()) == {"Slide", "Grip", "Hinge"}
    for name in ("Slide", "Grip", "Hinge"):
        control = scene.objects["CTRL • " + name]
        part = scene.objects["Assembly • " + name]
        joint = rig.pose.bones[name]
        assert part.parent == rig and part.parent_type == "BONE" and part.parent_bone == name
        assert len(joint.constraints) == 1 and joint.constraints[0].target == control
        assert joint.constraints[0].type == ("COPY_ROTATION" if name == "Hinge" else "COPY_LOCATION")
        assert joint.constraints[0].influence == 1 and not joint.constraints[0].mute
    return scene

def transforms(scene):
    records = {}
    for frame in frames:
        scene.frame_set(frame)
        for ob in scene.objects:
            if ob.type in assets:
                records[frame, ob.name] = tuple(x for row in ob.matrix_world for x in row)
    return records

s = load(master)
keys = [f for a in bpy.data.actions for f in a.fcurves]
assert len(keys) == 42 and sum(len(f.keyframe_points) for f in keys) == 8742
print("EDITABLE", len(s.objects), "objects,", len(bpy.data.materials), "materials,", len(keys), "F-curves")
with (bake.parent / "Wheels.csv").open(encoding="utf-8-sig") as f:
    travel = list(csv.DictReader(f))
assert len(travel) == 240
o = s.objects
case = o["PRODUCT • Departures"]
s.frame_set(1)
start = case.matrix_world.translation.copy()
scale = s.unit_settings.scale_length * 1000
assert abs(scale - 100.0) < .0001
camera = set()
for frame in frames:
    s.frame_set(frame)
    camera.add(tuple(s.camera.matrix_world.translation))
    inv = case.matrix_world.inverted()
    slide, grip, hinge = [inv @ o["Assembly • " + part].matrix_world for part in ("Slide", "Grip", "Hinge")]
    shift = (case.matrix_world.translation - start).x * scale
    angle = -degrees(atan2(hinge[1][0], hinge[0][0]))
    values = (shift, slide.translation.z * scale, grip.translation.z * scale, angle)
    reported = travel[frame - 1]
    assert int(reported["frame"]) == frame
    ref = [float(reported[k]) for k in ("straight_mm", "sleeve_mm", "grip_mm", "open_deg")]
    assert max(abs(x-y) for x, y in zip(values, ref)) < .0001
    if frame in (1, 50, 98, 165, 222, 240):
        print("FRAME", frame, "roll/slide/grip (mm) and lid (deg) %.2f %.2f %.2f %.2f" % values)
    if frame == 50:
        assert abs(values[2] - 234.8) < .0001
    if 98 <= frame <= 240:
        assert abs(shift - 394) < .0001
    if 159 <= frame <= 178:
        assert abs(angle - 137) < .0001
    if 222 <= frame <= 240:
        assert max(abs(x) for x in values[1:]) < .0001
assert len(camera) == 240
print("RIG 3 constrained bones, 240 sampled poses matched the exported motion table")
print("CAMERA 50 mm, 240 distinct positions")
a = transforms(s)
s = load(bake)
assert all(len(c.keyframe_points) == 240 for action in bpy.data.actions for c in action.fcurves)
b = transforms(s)
assert a.keys() == b.keys() and len(a) == 83760
delta = max(abs(x - y) for k in a for x, y in zip(a[k], b[k]))
assert delta < .00006
print("BAKE", len(a), "world matrices compared, max error", delta)
worst = 0
for row in rows:
    if int(row["frame"]) != s.frame_current:
        s.frame_set(int(row["frame"]))
    obj = s.objects[row["object"]]
    expected = [float(row[k]) for k in ("x","y","z","rx_rad","ry_rad","rz_rad","sx","sy","sz")]
    actual = [*obj.location, *obj.rotation_euler, *obj.scale]
    worst = max(worst, max(abs(x - y) for x, y in zip(expected, actual)))
assert worst < 1e-5
print("CSV", len(rows), "controller samples, max error", worst)
print("LINKS 0 missing or unpacked dependencies across both Blender files")
