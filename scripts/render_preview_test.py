import os
import glob
import shutil
import subprocess
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
ELEM_DIR = os.path.join(BASE_DIR, "assets", "elements")
RAW_DIR = os.path.join(BASE_DIR, "assets", "sprites_transparent")
PREV_TEMP = os.path.join(BASE_DIR, "render", "preview_temp")
OUT_MP4 = os.path.join(BASE_DIR, "render", "preview_test_elements.mp4")

if os.path.exists(PREV_TEMP):
    shutil.rmtree(PREV_TEMP)
os.makedirs(PREV_TEMP, exist_ok=True)

def load_scaled(path, max_w, max_h):
    img = Image.open(path).convert("RGBA")
    scale = min(max_w / img.width, max_h / img.height)
    return img.resize((int(img.width * scale), int(img.height * scale)), Image.Resampling.NEAREST)

def get_font(size):
    for p in [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

bg_siang = Image.open(os.path.join(ELEM_DIR, "backgrounds", "bg_studio_siang.png")).convert("RGBA")
bg_biru = Image.open(os.path.join(ELEM_DIR, "backgrounds", "bg_studio_biru.png")).convert("RGBA")
plant = Image.open(os.path.join(ELEM_DIR, "props", "prop_tanaman_hias.png")).convert("RGBA")
easel = load_scaled(os.path.join(ELEM_DIR, "props", "prop_papan_presentasi.png"), 420, 500)

# Meja & Laptop statis (880x360)
static_desk = Image.open(os.path.join(ELEM_DIR, "props", "prop_meja_dan_laptop_statis.png")).convert("RGBA")

# Karakter bersih di balik meja
char_duduk = [
    load_scaled(os.path.join(ELEM_DIR, "character_poses", f), 540, 660)
    for f in ["char_duduk_01_bicara.png", "char_duduk_04_jelaskan.png", "char_duduk_03_senyum.png", "char_duduk_02_ketik.png"]
]
walk_frames = [
    load_scaled(p, 520, 650)
    for p in sorted(glob.glob(os.path.join(RAW_DIR, "mang_kecon_02_side_right_walk_*.png")))
]
stand_frames = [
    load_scaled(os.path.join(ELEM_DIR, "character_poses", f), 520, 650)
    for f in ["pose_05_berdiri_sapa.png", "pose_07_berdiri_tunjuk.png", "pose_08_berdiri_senang.png"]
]

FLOOR_Y = 1455
FPS = 30
TOTAL_FRAMES = 180

for frame in range(1, TOTAL_FRAMES + 1):
    if frame <= 75:
        canvas = bg_siang.copy()
        canvas.alpha_composite(plant, (20, 1020))
        canvas.alpha_composite(plant, (820, 1020))

        c_idx = (frame // 9) % len(char_duduk)
        bob = -4 if (frame // 9) % 2 == 0 else 0
        c_img = char_duduk[c_idx]

        # 1. Layer Belakang: Karakter bersih sedikit ke kiri tengah agar laptop di kanan terlihat jelas
        cx = 210
        cy = FLOOR_Y - c_img.height + 25 + bob
        canvas.alpha_composite(c_img, (cx, cy))

        # 2. Layer Depan: Meja & Laptop Voxel statis menempel di lantai
        dx = (1080 - static_desk.width) // 2
        dy = FLOOR_Y - static_desk.height + 10
        canvas.alpha_composite(static_desk, (dx, dy))

        label = "TES 1: MEJA & LAPTOP BERSIH + GERAK TANGAN"
    elif frame <= 125:
        canvas = bg_biru.copy()
        canvas.alpha_composite(plant, (30, 1020))
        canvas.alpha_composite(easel, (570, FLOOR_Y - 515))
        prog = (frame - 76) / 49.0
        wx = int(40 + prog * 190)
        wf = walk_frames[((frame - 76) // 4) % len(walk_frames)]
        canvas.alpha_composite(wf, (wx, FLOOR_Y - wf.height + 35))
        label = "TES 2: BERJALAN SAMPING MASUK LAYAR"
    else:
        canvas = bg_biru.copy()
        canvas.alpha_composite(plant, (30, 1020))
        canvas.alpha_composite(easel, (570, FLOOR_Y - 515))
        sf = stand_frames[((frame - 126) // 10) % len(stand_frames)]
        bob = -4 if ((frame - 126) // 10) % 2 == 0 else 0
        canvas.alpha_composite(sf, (230, FLOOR_Y - sf.height + 35 + bob))
        label = "TES 3: BERDIRI PRESENTASI DI LANTAI"

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([130, 140, 950, 215], radius=30, fill=(25, 30, 42, 240))
    d.text((540, 177), label, fill=(255, 255, 255, 255), font=get_font(26), anchor="mm")

    canvas.convert("RGB").save(os.path.join(PREV_TEMP, f"prev_{frame:04d}.jpg"), quality=92)

ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([
    ffmpeg_exe, "-y", "-framerate", str(FPS),
    "-i", os.path.join(PREV_TEMP, "prev_%04d.jpg"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", OUT_MP4
], check=True)

shutil.rmtree(PREV_TEMP)
print(f"[OK] Preview baru tersimpan di: {OUT_MP4}")
