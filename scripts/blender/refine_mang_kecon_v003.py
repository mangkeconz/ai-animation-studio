import bpy
import json
import os
from mathutils import Vector

SOURCE = os.environ["MANG_KECON_SOURCE"]
OUTPUT = os.environ["MANG_KECON_OUTPUT"]
RENDERS = os.environ["MANG_KECON_RENDERS"]
REPORT = os.environ.get("MANG_KECON_REPORT")

bpy.ops.wm.open_mainfile(filepath=SOURCE)


def set_material(name, color, roughness=0.72, metallic=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


hair = set_material("Hair - dark brown", (0.105, 0.052, 0.032), 0.76)
hair_highlight = set_material("Hair - brown highlight", (0.16, 0.082, 0.052), 0.78)
vivid_blue = set_material("Work suit - vivid blue", (0.035, 0.18, 0.68), 0.72)
panel_blue = set_material("Work suit - secondary blue", (0.055, 0.27, 0.78), 0.70)
trouser_blue = set_material("Trousers - deep blue", (0.025, 0.095, 0.36), 0.74)
cyan = set_material("Sneakers - cyan", (0.07, 0.70, 0.86), 0.58)
skin = set_material("Skin - warm fair", (0.92, 0.68, 0.48), 0.72)
white = set_material("Sneakers - white", (0.92, 0.94, 0.96), 0.68)

for name in ("Hair - dark brown", "Hair - brown highlight"):
    mat = bpy.data.materials.get(name)
    if mat:
        mat.diffuse_color = mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value


def collection(name):
    result = bpy.data.collections.get(name)
    if result is None:
        result = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(result)
    return result


character_collection = collection("Mang_Kecon_Character")
props_collection = bpy.data.collections.get("Mang_Kecon_Props") or collection("Mang_Kecon_Props")
environment_collection = collection("Mang_Kecon_Environment")

for obj in list(bpy.data.objects):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    if obj.type == "MESH" and obj.name.startswith("Laptop"):
        props_collection.objects.link(obj)
    elif obj.type == "MESH" and obj.name == "Ground":
        environment_collection.objects.link(obj)
    elif obj.type in {"MESH", "CURVE", "SURFACE", "FONT", "META"}:
        character_collection.objects.link(obj)


def cube(name, location, dimensions, material, bevel=0.008):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel > 0:
        bevel_modifier = obj.modifiers.new("Subtle voxel bevel", "BEVEL")
        bevel_modifier.width = bevel
        bevel_modifier.segments = 1
        bevel_modifier.limit_method = "ANGLE"
        obj.modifiers.new("Weighted voxel normals", "WEIGHTED_NORMAL")
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    character_collection.objects.link(obj)
    return obj


# Rear hair is built in layered blocks and deliberately overlaps the side/top hair.
cube("Hair_Rear_Cap_Main", (0.0, 0.205, 1.68), (0.66, 0.23, 0.38), hair, 0.015)
cube("Hair_Rear_Layer_Upper", (0.0, 0.270, 1.84), (0.60, 0.16, 0.15), hair_highlight, 0.012)
cube("Hair_Rear_Layer_Middle", (0.0, 0.292, 1.70), (0.63, 0.13, 0.16), hair, 0.012)
cube("Hair_Rear_Layer_Lower", (0.0, 0.245, 1.56), (0.56, 0.18, 0.12), hair, 0.012)
cube("Hair_Rear_Left_Connector", (-0.285, 0.115, 1.66), (0.12, 0.36, 0.31), hair, 0.012)
cube("Hair_Rear_Right_Connector", (0.285, 0.115, 1.66), (0.12, 0.36, 0.31), hair, 0.012)
cube("Hair_Rear_Step_Left", (-0.21, 0.308, 1.79), (0.15, 0.08, 0.12), hair, 0.010)
cube("Hair_Rear_Step_Right", (0.21, 0.308, 1.79), (0.15, 0.08, 0.12), hair, 0.010)

# Refined collar, jacket panels, cuffs, pocket and cyan accent.
cube("Jacket_Collar_Center", (0.0, -0.201, 1.300), (0.18, 0.028, 0.075), panel_blue, 0.006)
cube("Jacket_Panel_Left", (-0.205, -0.205, 1.03), (0.018, 0.018, 0.38), panel_blue, 0.003)
cube("Jacket_Panel_Right", (0.205, -0.205, 1.03), (0.018, 0.018, 0.38), panel_blue, 0.003)
cube("Jacket_Hem_Front", (0.0, -0.185, 0.735), (0.47, 0.025, 0.045), vivid_blue, 0.006)
cube("Cuff_Left", (-0.37, -0.005, 0.825), (0.205, 0.285, 0.055), panel_blue, 0.008)
cube("Cuff_Right", (0.37, -0.005, 0.825), (0.205, 0.285, 0.055), panel_blue, 0.008)
cube("Cuff_Trim_Left", (-0.37, -0.155, 0.825), (0.205, 0.018, 0.035), cyan, 0.004)
cube("Cuff_Trim_Right", (0.37, -0.155, 0.825), (0.205, 0.018, 0.035), cyan, 0.004)
cube("Chest_Pocket_Flap", (0.16, -0.214, 1.205), (0.125, 0.018, 0.028), panel_blue, 0.004)
cube("Chest_Cyan_Accent_Refined", (0.16, -0.225, 1.125), (0.052, 0.010, 0.052), cyan, 0.003)

# Trouser panel segmentation and knee definition.
cube("Trouser_Left_Seam", (-0.16, -0.143, 0.49), (0.018, 0.018, 0.46), panel_blue, 0.004)
cube("Trouser_Right_Seam", (0.16, -0.143, 0.49), (0.018, 0.018, 0.46), panel_blue, 0.004)
cube("Knee_Panel_Left", (-0.16, -0.155, 0.48), (0.180, 0.022, 0.105), panel_blue, 0.006)
cube("Knee_Panel_Right", (0.16, -0.155, 0.48), (0.180, 0.022, 0.105), panel_blue, 0.006)
cube("Sneaker_Cyan_Band_Left", (-0.16, -0.055, 0.035), (0.282, 0.442, 0.050), cyan, 0.012)
cube("Sneaker_Cyan_Band_Right", (0.16, -0.055, 0.035), (0.282, 0.442, 0.050), cyan, 0.012)

scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 64
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"

world = scene.world
if world:
    world.color = (0.82, 0.84, 0.88)

for light in (bpy.data.objects.get("Key_Light"), bpy.data.objects.get("Fill_Light"), bpy.data.objects.get("Rim_Light")):
    if light and light.type == "LIGHT":
        if light.name == "Key_Light":
            light.data.energy = 720
            light.data.size = 4.5
        elif light.name == "Fill_Light":
            light.data.energy = 460
            light.data.size = 3.5
        else:
            light.data.energy = 520
            light.data.size = 3.5


def render_view(name, location, target=(0.0, 0.0, 0.84)):
    camera_data = bpy.data.cameras.new("V003_Camera_" + name)
    camera = bpy.data.objects.new("V003_Camera_" + name, camera_data)
    scene.collection.objects.link(camera)
    camera.location = location
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = 2.05
    scene.camera = camera
    scene.render.filepath = os.path.join(RENDERS, name.lower() + ".png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(camera, do_unlink=True)
    bpy.data.cameras.remove(camera_data)


os.makedirs(RENDERS, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)
render_view("Front", (0.0, -5.5, 1.05))
render_view("Side", (5.5, 0.0, 1.05))
render_view("Opposite_Side", (-5.5, 0.0, 1.05))
render_view("Back", (0.0, 5.5, 1.05))
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)

laptop_names = {
    obj.name for obj in bpy.data.objects
    if obj.name.startswith("Laptop")
}
character_points = []
for obj in bpy.data.objects:
    if obj.type != "MESH" or obj.name == "Ground" or obj.name in laptop_names:
        continue
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    character_points.extend(
        evaluated.matrix_world @ Vector(corner)
        for corner in evaluated.bound_box
    )

report = {
    "output": bpy.data.filepath,
    "source": SOURCE,
    "blender_version": bpy.app.version_string,
    "object_count": len(bpy.data.objects),
    "mesh_count": len([obj for obj in bpy.data.objects if obj.type == "MESH"]),
    "character_mesh_count": len([
        obj for obj in bpy.data.objects
        if obj.type == "MESH"
        and obj.name != "Ground"
        and not obj.name.startswith("Laptop")
    ]),
    "laptop_prop_count": len(laptop_names),
    "collections": [collection.name for collection in bpy.data.collections],
    "character_dimensions_m": {
        "width_x": round(max(p.x for p in character_points) - min(p.x for p in character_points), 4),
        "depth_y": round(max(p.y for p in character_points) - min(p.y for p in character_points), 4),
        "height_z": round(max(p.z for p in character_points) - min(p.z for p in character_points), 4),
    },
    "rear_hair_added": [
        "Hair_Rear_Cap_Main",
        "Hair_Rear_Layer_Upper",
        "Hair_Rear_Layer_Middle",
        "Hair_Rear_Layer_Lower",
        "Hair_Rear_Left_Connector",
        "Hair_Rear_Right_Connector",
        "Hair_Rear_Step_Left",
        "Hair_Rear_Step_Right",
    ],
    "renders": [
        os.path.join(RENDERS, "front.png"),
        os.path.join(RENDERS, "side.png"),
        os.path.join(RENDERS, "opposite_side.png"),
        os.path.join(RENDERS, "back.png"),
    ],
}

print("B3_1_G_REFINEMENT_RESULT")
print(json.dumps(report, indent=2))
if REPORT:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=2)
