import bpy
import os
import glob
import re
import math

# Buka scene yang sudah dibuat (baik base maupun yang sudah ada kartu topiknya)
blend_path = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\assets\mang_kecon_base.blend"
bpy.ops.wm.open_mainfile(filepath=blend_path)
scene = bpy.context.scene
fps = scene.render.fps

# --- LANGKAH WAJIB: HAPUS KARAKTER KUBUS LAMA & PASANG SPRITE MANG KECON ---
kubus_names = [
    "MangKecon_Root", "Torso", "Head", "Peci", "Eye_L", "Eye_R", "Mouth",
    "Arm_L", "Arm_R", "Leg_L", "Leg_R", "Hair_Top", "Hair_Back", "Hair_Side_L",
    "Hair_Side_R", "Brow_L", "Brow_R", "Mustache", "Goatee", "Logo_Dada",
    "Hand_L", "Hand_R", "Shoe_L", "Shoe_R", "Sole_L", "Sole_R"
]
for obj in list(bpy.data.objects):
    if obj.name in kubus_names or obj.name.startswith("Sprite_"):
        bpy.data.objects.remove(obj, do_unlink=True)

if "MangKecon_SpriteRoot" in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects["MangKecon_SpriteRoot"], do_unlink=True)

# Cari semua file gambar di assets\sprites_transparent (termasuk subfolder jika ada)
sprite_dir = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\assets\sprites_transparent"
sprite_files = sorted(
    glob.glob(os.path.join(sprite_dir, "**", "*.png"), recursive=True) +
    glob.glob(os.path.join(sprite_dir, "**", "*.webp"), recursive=True)
)

if not sprite_files:
    raise FileNotFoundError(f"TIDAK ADA FILE GAMBAR di {sprite_dir}! Pastikan file PNG ada di folder tersebut.")

bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, -0.2, 0))
sprite_root = bpy.context.active_object
sprite_root.name = "MangKecon_SpriteRoot"

for idx, img_path in enumerate(sprite_files):
    img = bpy.data.images.load(img_path)
    w, h = img.size
    aspect = (w / h) if h > 0 else 1.0
    
    # Tinggi sprite 2.15 unit agar pas di bawah kartu topik atas (seperti di video_1.mp4)
    plane_h = 2.15
    plane_w = plane_h * aspect
    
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
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    
    out_node = nodes.new(type='ShaderNodeOutputMaterial')
    
    links.new(tex_node.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(tex_node.outputs['Alpha'], bsdf.inputs['Alpha'])
    links.new(bsdf.outputs['BSDF'], out_node.inputs['Surface'])
    
    plane.data.materials.append(mat)
    plane.hide_viewport = (idx != 0)
    plane.hide_render = (idx != 0)

print(f"SUKSES: {len(sprite_files)} sprite Mang Kecon dipasang menggantikan karakter kubus!")

# --- SINKRONISASI AUDIO & SUBTITLE SRT ---
audio_mp3 = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\audio\narasi.mp3"
srt_path = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\audio\narasi.srt"
sprite_objs = sorted([obj for obj in bpy.data.objects if obj.name.startswith("Sprite_")], key=lambda o: o.name)

if not scene.sequence_editor:
    scene.sequence_editor_create()

strips = scene.sequence_editor.strips
for seq in list(strips):
    strips.remove(seq)

sound_strip = strips.new_sound("Narasi", audio_mp3, channel=1, frame_start=1)
total_frames = int(sound_strip.frame_duration) + 15
scene.frame_end = total_frames

def srt_time_to_frame(time_str, fps):
    h, m, s_ms = time_str.strip().split(':')
    s, ms = s_ms.split(',')
    total_sec = int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0
    return max(1, int(round(total_sec * fps)))

with open(srt_path, "r", encoding="utf-8") as f:
    srt_content = f.read()

def set_active_sprite(frame, active_idx):
    scene.frame_set(frame)
    for i, obj in enumerate(sprite_objs):
        visible = (i == active_idx)
        obj.hide_render = not visible
        obj.hide_viewport = not visible
        obj.keyframe_insert(data_path="hide_render")
        obj.keyframe_insert(data_path="hide_viewport")

set_active_sprite(1, 0)
sprite_root.scale = (1.0, 1.0, 1.0)
sprite_root.keyframe_insert(data_path="scale")

blocks = re.split(r'\n\s*\n', srt_content.strip())
num_sprites = len(sprite_objs)

for idx, block in enumerate(blocks):
    lines = block.strip().splitlines()
    if len(lines) >= 3:
        time_match = re.match(r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})', lines[1])
        if time_match:
            start_frame = srt_time_to_frame(time_match.group(1), fps)
            end_frame = srt_time_to_frame(time_match.group(2), fps)
            durasi_frame = max(15, end_frame - start_frame)
            
            sub_text = " ".join(lines[2:])
            txt_strip = strips.new_effect(
                name=f"Sub_{idx+1}",
                type='TEXT',
                channel=2,
                frame_start=start_frame,
                length=durasi_frame
            )
            txt_strip.text = sub_text
            txt_strip.font_size = 56
            txt_strip.color = (1.0, 0.92, 0.25, 1.0)
            txt_strip.location[0] = 0.5
            txt_strip.location[1] = 0.16
            txt_strip.wrap_width = 0.82
            txt_strip.use_box = True
            txt_strip.box_color = (0.05, 0.05, 0.05, 0.75)
            txt_strip.box_margin = 0.02

            step_count = 0
            for f in range(start_frame, end_frame, 6):
                sprite_idx = (idx + step_count) % num_sprites
                set_active_sprite(f, sprite_idx)
                bounce_z = 1.03 if step_count % 2 == 0 else 0.98
                bounce_x = 0.98 if step_count % 2 == 0 else 1.02
                sprite_root.scale = (bounce_x, 1.0, bounce_z)
                sprite_root.keyframe_insert(data_path="scale")
                step_count += 1
            
            set_active_sprite(end_frame + 1, 0)
            scene.frame_set(end_frame + 1)
            sprite_root.scale = (1.0, 1.0, 1.0)
            sprite_root.keyframe_insert(data_path="scale")

scene.render.use_sequencer = True
bpy.ops.wm.save_as_mainfile(filepath=r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\assets\mang_kecon_ready.blend")
