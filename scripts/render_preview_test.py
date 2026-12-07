import os
import json
import math
import shutil
import subprocess
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
ELEM_DIR = os.path.join(BASE_DIR, "assets", "elements")
POSE_DIR = os.path.join(ELEM_DIR, "character_poses")
PREV_TEMP = os.path.join(BASE_DIR, "render", "preview_temp")
OUT_MP4 = os.path.join(BASE_DIR, "render", "preview_test_elements.mp4")

if os.path.exists(PREV_TEMP):
    shutil.rmtree(PREV_TEMP)
os.makedirs(PREV_TEMP, exist_ok=True)

with open(os.path.join(POSE_DIR, "poses_manifest.json"), "r", encoding="utf-8") as mf:
    manifest = json.load(mf)

def load_soft_voxel(path, target_w, target_h):
    img = Image.open(path).convert("RGBA")
    scale = min(target_w / img.width, target_h / img.height)
    new_w, new_h = int(img.width * scale), int(img.height * scale)
    smooth = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    canvas.alpha_composite(smooth, ((target_w - new_w) // 2, target_h - new_h))
    return canvas

def make_shadow(w, h):
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([0, 0, w, h], fill=(15, 23, 42, 55))
    return sh.filter(ImageFilter.GaussianBlur(radius=10))

def get_font(size):
    for p in [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

bg_siang = Image.open(os.path.join(ELEM_DIR, "backgrounds", "bg_studio_siang.png")).convert("RGBA")
bg_biru = Image.open(os.path.join(ELEM_DIR, "backgrounds", "bg_studio_biru.png")).convert("RGBA")
plant = Image.open(os.path.join(ELEM_DIR, "props", "prop_tanaman_hias.png")).convert("RGBA")
easel = Image.open(os.path.join(ELEM_DIR, "props", "prop_papan_presentasi.png")).convert("RGBA").resize((420, 500), Image.Resampling.LANCZOS)
static_desk = Image.open(os.path.join(ELEM_DIR, "props", "prop_meja_dan_laptop_statis.png")).convert("RGBA")

char_duduk = [load_soft_voxel(os.path.join(POSE_DIR, f), 540, 660) for f in manifest["duduk_tanpa_meja"]]
walk_right = [load_soft_voxel(os.path.join(POSE_DIR, f), 520, 650) for f in manifest["berjalan_kanan"]]
stand_poses = [load_soft_voxel(os.path.join(POSE_DIR, f), 520, 650) for f in manifest["berdiri_bicara_presentasi"][:3]]

sh_desk = make_shadow(840, 46)
sh_stand = make_shadow(280, 44)
FLOOR_Y = 1455
FPS = 30
TOTAL_FRAMES = 180

for frame in range(1, TOTAL_FRAMES + 1):
    t = (frame - 1) / float(FPS)
    smooth_y = int(round(math.sin(t * 2.8) * 2.2 + math.sin(t * 11.0) * 1.6))

    if frame <= 75:
        canvas = bg_siang.copy()
        canvas.alpha_composite(plant, (20, 1020))
        canvas.alpha_composite(plant, (820, 1020))
        # Hanya 1x pergantian pose halus di detik ke-1.3 (cross-fade 10 frame)
        if frame < 35:
            c_img = char_duduk[0]
        elif frame < 45:
            c_img = Image.blend(char_duduk[0], char_duduk[3], (frame - 35) / 10.0)
        else:
            c_img = char_duduk[3]
        canvas.alpha_composite(c_img, (210, FLOOR_Y - c_img.height + 25 + smooth_y))
        dx = (1080 - static_desk.width) // 2
        dy = FLOOR_Y - static_desk.height + 10
        canvas.alpha_composite(sh_desk, (dx + 20, FLOOR_Y - 12))
        canvas.alpha_composite(static_desk, (dx, dy))
        label = "SOFT VOXEL 1: DUDUK TENANG & CROSS-FADE HALUS"
    elif frame <= 123:
        canvas = bg_biru.copy()
        canvas.alpha_composite(plant, (30, 1020))
        canvas.alpha_composite(easel, (570, FLOOR_Y - 515))
        raw_p = (frame - 76) / 47.0
        ease_p = 1.0 - pow(1.0 - raw_p, 3)
        wx = int(40 + ease_p * 190)
        step_bob = int(abs(math.sin(raw_p * math.pi * 4)) * -5)
        wf = walk_right[((frame - 76) // 5) % len(walk_right)]
        canvas.alpha_composite(sh_stand, (wx + 120, FLOOR_Y + 12))
        canvas.alpha_composite(wf, (wx, FLOOR_Y - wf.height + 35 + step_bob))
        label = "SOFT VOXEL 2: BERJALAN EASE-OUT LEMBUT"
    else:
        canvas = bg_biru.copy()
        canvas.alpha_composite(plant, (30, 1020))
        canvas.alpha_composite(easel, (570, FLOOR_Y - 515))
        if frame < 148:
            sf = stand_poses[0]
        elif frame < 158:
            sf = Image.blend(stand_poses[0], stand_poses[1], (frame - 148) / 10.0)
        else:
            sf = stand_poses[1]
        canvas.alpha_composite(sh_stand, (230 + 120, FLOOR_Y + 12))
        canvas.alpha_composite(sf, (230, FLOOR_Y - sf.height + 35 + smooth_y))
        label = "SOFT VOXEL 3: BERDIRI NATURAL + BAYANGAN LANTAI"

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([110, 140, 970, 215], radius=30, fill=(25, 30, 42, 240))
    d.text((540, 177), label, fill=(255, 255, 255, 255), font=get_font(25), anchor="mm")
    canvas.convert("RGB").save(os.path.join(PREV_TEMP, f"prev_{frame:04d}.jpg"), quality=92)

ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([
    ffmpeg_exe, "-y", "-framerate", str(FPS),
    "-i", os.path.join(PREV_TEMP, "prev_%04d.jpg"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", OUT_MP4
], check=True)
shutil.rmtree(PREV_TEMP)
print(f"[OK] Preview Soft Voxel 6 detik selesai di: {OUT_MP4}")
