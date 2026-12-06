import bpy
import os
import glob
import math
import json

with open(r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\config.json", "r", encoding="utf-8-sig") as f:
    cfg = json.load(f)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

res_x, res_y = cfg["resolution"][0], cfg["resolution"][1]
scene.render.resolution_x = res_x
scene.render.resolution_y = res_y
scene.render.resolution_percentage = 100
scene.render.fps = cfg["fps"]
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 32

def create_stage_box(name, location, scale, color_rgba):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    mat = bpy.data.materials.new(name=f"Mat_{name}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = color_rgba
    bsdf.inputs['Roughness'].default_value = 0.85
    obj.data.materials.append(mat)
    return obj

# Panggung studio pastel
floor = create_stage_box("Floor", (0, 1.5, -0.05), (16, 16, 0.1), (0.85, 0.90, 0.96, 1.0))
wall = create_stage_box("Wall", (0, 3.5, 4), (16, 0.2, 14), (0.91, 0.95, 0.99, 1.0))

sprite_dir = cfg["default_sprite_dir"]
desk_poses = sorted(glob.glob(os.path.join(sprite_dir, "mang_kecon_06_poses_desk_action_*.png")))
expr_poses = [
    os.path.join(sprite_dir, f"mang_kecon_05_expressions_turn_0{i}.png")
    for i in range(1, 5)
    if os.path.exists(os.path.join(sprite_dir, f"mang_kecon_05_expressions_turn_0{i}.png"))
]

sprite_files = desk_poses + expr_poses
if not sprite_files:
    sprite_files = sorted(glob.glob(os.path.join(sprite_dir, "*.png")))

bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, -0.2, 0))
sprite_root = bpy.context.active_object
sprite_root.name = "MangKecon_SpriteRoot"

max_plane_w = 0.0
plane_h = 2.15

for idx, img_path in enumerate(sprite_files):
    img = bpy.data.images.load(img_path)
    w, h = img.size
    aspect = (w / h) if h > 0 else 1.0
    plane_w = plane_h * aspect
    if plane_w > max_plane_w:
        max_plane_w = plane_w
    
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, plane_h / 2.0))
    plane = bpy.context.active_object
    plane.name = f"Sprite_{idx:02d}_{os.path.splitext(os.path.basename(img_path))[0]}"
    plane.scale = (plane_w, plane_h, 1.0)
    plane.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    plane.parent = sprite_root
    
    mat = bpy.data.materials.new(name=f"Mat_{plane.name}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    tex_node = nodes.new(type='ShaderNodeTexImage')
    tex_node.image = img
    tex_node.interpolation = 'Closest'
    
    bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = 0.75
    
    out_node = nodes.new(type='ShaderNodeOutputMaterial')
    
    links.new(tex_node.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(tex_node.outputs['Alpha'], bsdf.inputs['Alpha'])
    links.new(bsdf.outputs['BSDF'], out_node.inputs['Surface'])
    
    plane.data.materials.append(mat)
    plane.hide_viewport = (idx != 0)
    plane.hide_render = (idx != 0)

# Pencahayaan
bpy.ops.object.light_add(type='AREA', location=(-2.0, -3.5, 4.2))
key_light = bpy.context.active_object
key_light.data.energy = 550
key_light.data.size = 4.5
key_light.rotation_euler = (math.radians(55), 0, math.radians(-25))

bpy.ops.object.light_add(type='AREA', location=(2.2, -3.0, 2.8))
fill_light = bpy.context.active_object
fill_light.data.energy = 280
fill_light.data.size = 4.0
fill_light.rotation_euler = (math.radians(70), 0, math.radians(30))

# Hitung jarak kamera otomatis agar seluruh meja masuk + margin kosong 14% di kiri & kanan
bpy.ops.object.camera_add(location=(0, -6.0, 1.25))
cam = bpy.context.active_object
cam.rotation_euler = (math.radians(88.5), 0, 0)
scene.camera = cam

# Pada kamera vertikal (9:16), Blender menggunakan sensor_width untuk sisi terpanjang (tinggi)
# Lebar horizontal yang terlihat pada jarak d adalah: d * (sensor_width / lens) * (res_x / res_y)
target_visible_width = max_plane_w * 1.28  # 1.28x lebar meja = ada ruang kosong di kiri & kanan meja
cam_distance = target_visible_width * (cam.data.lens / cam.data.sensor_width) * (res_y / res_x)
cam.location.y = -0.2 - cam_distance

bpy.ops.wm.save_as_mainfile(filepath=cfg["base_blend_file"])

# Render 1 gambar preview statis
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\render\preview_sprite.png"
bpy.ops.render.render(write_still=True)

print(f"BERHASIL: Jarak kamera diatur ke {cam_distance:.2f}m untuk lebar meja {max_plane_w:.2f}m.")
