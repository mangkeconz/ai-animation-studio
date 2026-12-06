import bpy
import math
import os
from mathutils import Vector

# ---------------------------------------------------------
# Mang Kecon - Soft Voxel Blockout v001
# Units: meters | Target height: approximately 1.70 m
# ---------------------------------------------------------

OUTPUT = os.environ.get("MANG_KECON_OUTPUT")
RENDERS = os.environ.get("MANG_KECON_RENDERS")

if not OUTPUT or not RENDERS:
    raise RuntimeError("Output environment variables are missing.")

if os.path.exists(OUTPUT):
    raise RuntimeError("Refusing to overwrite existing BLEND file.")

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
os.makedirs(RENDERS, exist_ok=True)

# Clear default scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

for datablocks in (bpy.data.materials,):
    pass

# Materials
def make_mat(name, color, roughness=0.82):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

mats = {
    "skin": make_mat("Skin - warm fair", (0.88, 0.59, 0.39)),
    "hair": make_mat("Hair - dark brown", (0.105, 0.055, 0.035)),
    "hair2": make_mat("Hair - brown highlight", (0.16, 0.085, 0.055)),
    "blue": make_mat("Work suit - vivid blue", (0.025, 0.12, 0.58)),
    "blue2": make_mat("Work suit - secondary blue", (0.035, 0.19, 0.72)),
    "pants": make_mat("Trousers - deep blue", (0.018, 0.075, 0.28)),
    "white": make_mat("Sneakers - white", (0.88, 0.91, 0.94)),
    "cyan": make_mat("Sneakers - cyan", (0.08, 0.68, 0.86)),
    "black": make_mat("Eyes and brows", (0.012, 0.009, 0.008)),
    "beard": make_mat("Moustache and goatee", (0.055, 0.027, 0.018)),
    "pink": make_mat("Cheeks", (0.95, 0.36, 0.32)),
    "metal": make_mat("Zipper and details", (0.65, 0.78, 0.82)),
}

def cube(name, loc, scale, material, bevel=0.018):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(mats[material])
    if bevel > 0:
        mod = obj.modifiers.new("Soft voxel edge", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = 'ANGLE'
        mod2 = obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

# Coordinate convention: character faces -Y.
# Shoes and feet
cube("Shoe_Left", (-0.16, -0.055, 0.105), (0.27, 0.43, 0.19), "white", 0.035)
cube("Shoe_Right", (0.16, -0.055, 0.105), (0.27, 0.43, 0.19), "white", 0.035)
cube("Sole_Left", (-0.16, -0.06, 0.035), (0.28, 0.44, 0.055), "cyan", 0.012)
cube("Sole_Right", (0.16, -0.06, 0.035), (0.28, 0.44, 0.055), "cyan", 0.012)

# Legs and trousers
cube("Leg_Left", (-0.16, 0.015, 0.48), (0.235, 0.29, 0.63), "pants", 0.025)
cube("Leg_Right", (0.16, 0.015, 0.48), (0.235, 0.29, 0.63), "pants", 0.025)
cube("Knee_Left", (-0.16, -0.139, 0.48), (0.17, 0.025, 0.12), "blue", 0.008)
cube("Knee_Right", (0.16, -0.139, 0.48), (0.17, 0.025, 0.12), "blue", 0.008)

# Torso and work jacket
cube("Torso", (0, 0.015, 1.02), (0.57, 0.34, 0.57), "blue", 0.035)
cube("Jacket_Front", (0, -0.168, 1.02), (0.48, 0.025, 0.48), "blue2", 0.012)
cube("Jacket_Zipper", (0, -0.187, 1.02), (0.018, 0.012, 0.42), "metal", 0.004)
cube("Collar_Left", (-0.105, -0.19, 1.285), (0.13, 0.035, 0.09), "blue", 0.008)
cube("Collar_Right", (0.105, -0.19, 1.285), (0.13, 0.035, 0.09), "blue", 0.008)
cube("Chest_Pocket", (0.16, -0.19, 1.12), (0.12, 0.025, 0.13), "blue", 0.008)
cube("Chest_Cyan_Accent", (0.16, -0.208, 1.13), (0.045, 0.008, 0.045), "cyan", 0.003)

# Neck
cube("Neck", (0, 0.0, 1.335), (0.20, 0.22, 0.15), "skin", 0.018)

# Arms, cuffs and hands
for side, x in (("Left", -0.37), ("Right", 0.37)):
    cube("UpperArm_" + side, (x, 0.005, 1.12), (0.20, 0.29, 0.36), "blue", 0.025)
    cube("Forearm_" + side, (x, -0.005, 0.91), (0.18, 0.27, 0.19), "blue2", 0.018)
    cube("Hand_" + side, (x, -0.015, 0.78), (0.15, 0.18, 0.16), "skin", 0.025)

# Head
cube("Head", (0, -0.005, 1.535), (0.66, 0.48, 0.56), "skin", 0.035)

# Ears
cube("Ear_Left", (-0.345, -0.005, 1.52), (0.09, 0.17, 0.17), "skin", 0.018)
cube("Ear_Right", (0.345, -0.005, 1.52), (0.09, 0.17, 0.17), "skin", 0.018)

# Layered voxel hair cap
cube("Hair_Main", (0, 0.015, 1.825), (0.70, 0.51, 0.17), "hair", 0.018)
cube("Hair_Top_Layer", (0, 0.025, 1.91), (0.55, 0.43, 0.075), "hair2", 0.012)
cube("Hair_Front_Band", (0, -0.245, 1.77), (0.66, 0.055, 0.12), "hair", 0.012)
for side, x in (("Left", -0.29), ("Right", 0.29)):
    cube("Hair_Side_" + side, (x, -0.02, 1.66), (0.10, 0.43, 0.25), "hair", 0.012)

# Eyes and eyebrows on front (-Y)
for side, x in (("Left", -0.145), ("Right", 0.145)):
    cube("Eyebrow_" + side, (x, -0.257, 1.63), (0.13, 0.035, 0.035), "black", 0.006)
    cube("Eye_" + side, (x, -0.259, 1.565), (0.065, 0.025, 0.065), "black", 0.008)

# Nose, moustache and goatee
cube("Nose", (0, -0.275, 1.49), (0.075, 0.075, 0.075), "skin", 0.012)
cube("Moustache_Left", (-0.055, -0.285, 1.435), (0.095, 0.035, 0.035), "beard", 0.008)
cube("Moustache_Right", (0.055, -0.285, 1.435), (0.095, 0.035, 0.035), "beard", 0.008)
cube("Goatee", (0, -0.265, 1.385), (0.09, 0.045, 0.085), "beard", 0.012)

# Subtle cheeks
cube("Cheek_Left", (-0.235, -0.252, 1.47), (0.07, 0.018, 0.045), "pink", 0.008)
cube("Cheek_Right", (0.235, -0.252, 1.47), (0.07, 0.018, 0.045), "pink", 0.008)

# Scene and floor
floor_mat = make_mat("Studio floor", (0.72, 0.79, 0.86))
cube("Ground", (0, 0, -0.045), (200, 200, 0.08), None, 0)

# Lighting
world = bpy.context.scene.world
world.color = (0.8, 0.8, 0.8)

def area_light(name, loc, power, size):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector((0, 0, 0.9)) - obj.location).to_track_quat('-Z', 'Y').to_euler()

area_light("Key_Light", ( -3, -4, 5), 480, 4)
area_light("Fill_Light", ( 4, -2, 3), 300, 3)
area_light("Rim_Light", ( 0, 3, 4), 420, 3)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 32
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.display.shading.light = 'STUDIO'

# Camera helper
def render_view(name, location, target=(0, 0, 0.95)):
    cam_data = bpy.data.cameras.new("Camera_" + name)
    cam = bpy.data.objects.new("Camera_" + name, cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = 2.35
    scene.camera = cam
    scene.render.filepath = os.path.join(RENDERS, name.lower() + ".png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

# Save editable source before rendering
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)

render_view("Front", (0, -5.5, 1.15))
render_view("Side", (5.5, 0, 1.15))
render_view("Back", (0, 5.5, 1.15))

# Save final scene state
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)

print("B3.1_BLOCKOUT_CREATED:", OUTPUT)
print("B3.1_RENDER_DIRECTORY:", RENDERS)
print("B3.1_OBJECT_COUNT:", len(bpy.data.objects))

