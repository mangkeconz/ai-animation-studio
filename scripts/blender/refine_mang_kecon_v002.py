import bpy, os, json
from mathutils import Vector

SOURCE = os.environ["MANG_KECON_SOURCE"]
OUTPUT = os.environ["MANG_KECON_OUTPUT"]
RENDERS = os.environ["MANG_KECON_RENDERS"]
bpy.ops.wm.open_mainfile(filepath=SOURCE)

character_meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "Ground"]
if not character_meshes:
    raise RuntimeError("No character meshes found.")

depsgraph = bpy.context.evaluated_depsgraph_get()
bounds = []
for obj in character_meshes:
    ev = obj.evaluated_get(depsgraph)
    bounds.extend(ev.matrix_world @ Vector(c) for c in ev.bound_box)
min_z = min(p.z for p in bounds)
max_z = max(p.z for p in bounds)
current_height = max_z - min_z
target_height = 1.70
factor = target_height / current_height
if current_height <= 0:
    raise RuntimeError("Invalid character height.")

# Uniform scaling retains the approved blockout proportions.
for obj in character_meshes:
    obj.location = Vector((obj.location.x * factor, obj.location.y * factor,
                           (obj.location.z - min_z) * factor))
    obj.scale = obj.scale * factor

# Separate laptop prop collection; it is not attached to the neutral-pose hands.
props = bpy.data.collections.new("Mang_Kecon_Props")
bpy.context.scene.collection.children.link(props)

def mat(name, color, roughness=0.7, metallic=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return m

materials = {
    "body": mat("Laptop - graphite casing", (0.075, 0.095, 0.13), 0.48, 0.2),
    "screen": mat("Laptop - dark screen", (0.012, 0.035, 0.065), 0.32),
    "display": mat("Laptop - cyan display", (0.035, 0.32, 0.48), 0.38),
    "keys": mat("Laptop - keyboard keys", (0.22, 0.27, 0.33), 0.62),
    "accent": mat("Laptop - cyan accent", (0.04, 0.72, 0.88), 0.42)
}

def pcube(name, loc, dims, key, bevel=0.005):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(materials[key])
    if bevel:
        b = o.modifiers.new("Soft accessory edges", "BEVEL")
        b.width = bevel
        b.segments = 1
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    for c in list(o.users_collection):
        c.objects.unlink(o)
    props.objects.link(o)
    return o

cx, cy = 0.78, -0.12
pcube("Laptop_Base", (cx, cy, 0.026), (0.40, 0.29, 0.035), "body", 0.009)
pcube("Laptop_Keyboard_Deck", (cx, cy - 0.018, 0.046), (0.36, 0.235, 0.008), "keys", 0.003)
pcube("Laptop_Trackpad", (cx, cy - 0.105, 0.052), (0.105, 0.065, 0.004), "display", 0.002)
pcube("Laptop_Screen_Casing", (cx, cy + 0.125, 0.185), (0.40, 0.026, 0.285), "body", 0.009)
pcube("Laptop_Screen_Display", (cx, cy + 0.109, 0.19), (0.355, 0.008, 0.235), "screen", 0.003)
pcube("Laptop_Display_Accent", (cx, cy + 0.103, 0.19), (0.025, 0.004, 0.025), "accent", 0.002)
pcube("Laptop_Hinge", (cx, cy + 0.105, 0.052), (0.34, 0.025, 0.018), "body", 0.004)

for row in range(3):
    for col in range(10):
        pcube("Laptop_Key_R%d_C%d" % (row+1, col+1),
              (cx - 0.155 + col*0.034, cy + 0.045 - row*0.032, 0.052),
              (0.023, 0.018, 0.004), "body", 0.001)

scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 48
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"

def render_view(name, location, target=(0, 0, 0.84)):
    cd = bpy.data.cameras.new("Refinement_Camera_" + name)
    cam = bpy.data.objects.new("Refinement_Camera_" + name, cd)
    scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cd.type = "ORTHO"
    cd.ortho_scale = 2.05
    scene.camera = cam
    scene.render.filepath = os.path.join(RENDERS, name.lower() + ".png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cd)

bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)
render_view("Front", (0, -5.5, 1.05))
render_view("Side", (5.5, 0, 1.05))
render_view("Back", (0, 5.5, 1.05))
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)

# Character-only dimensions exclude the Ground and separately modeled laptop.
final_points = []
laptop_names = {"Laptop_Base", "Laptop_Keyboard_Deck", "Laptop_Trackpad",
                "Laptop_Screen_Casing", "Laptop_Screen_Display",
                "Laptop_Display_Accent", "Laptop_Hinge"}
for o in bpy.data.objects:
    if o.type == "MESH" and o.name != "Ground" and o.name not in laptop_names and not o.name.startswith("Laptop_Key_"):
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        final_points.extend(ev.matrix_world @ Vector(c) for c in ev.bound_box)

report = {
    "output": bpy.data.filepath,
    "blender_version": bpy.app.version_string,
    "original_height_m": round(current_height, 4),
    "target_height_m": target_height,
    "uniform_scale_factor": round(factor, 6),
    "character_dimensions_m": {
        "width_x": round(max(p.x for p in final_points)-min(p.x for p in final_points), 4),
        "depth_y": round(max(p.y for p in final_points)-min(p.y for p in final_points), 4),
        "height_z": round(max(p.z for p in final_points)-min(p.z for p in final_points), 4)
    },
    "character_mesh_count": len(character_meshes),
    "laptop_accessory_objects": len(props.objects),
    "render_engine": scene.render.engine
}
print("B3_1_E_REFINEMENT_RESULT")
print(json.dumps(report, indent=2))
