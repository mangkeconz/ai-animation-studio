import os
import shutil
from PIL import Image, ImageDraw

BASE_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
RAW_DIR = os.path.join(BASE_DIR, "assets", "sprites_transparent")
CHAR_DIR = os.path.join(BASE_DIR, "assets", "elements", "character_poses")
PROP_DIR = os.path.join(BASE_DIR, "assets", "elements", "props")
os.makedirs(CHAR_DIR, exist_ok=True)
os.makedirs(PROP_DIR, exist_ok=True)

# A. Buat sprite Meja Kayu + Laptop Silver + Cangkir bergaya Voxel yang 100% bersih (880x360)
desk = Image.new("RGBA", (880, 360), (0, 0, 0, 0))
d = ImageDraw.Draw(desk)

# Kaki meja biru-abu voxel (kiri & kanan)
d.rectangle([75, 195, 118, 355], fill=(35, 68, 115, 255), outline=(22, 42, 75, 255), width=3)
d.rectangle([762, 195, 805, 355], fill=(35, 68, 115, 255), outline=(22, 42, 75, 255), width=3)

# Daun meja kayu voxel (lapisan atas terang + ketebalan depan)
d.rounded_rectangle([25, 152, 855, 180], radius=8, fill=(235, 195, 145, 255), outline=(175, 130, 82, 255), width=3)
d.rounded_rectangle([25, 174, 855, 198], radius=6, fill=(204, 158, 106, 255), outline=(160, 115, 70, 255), width=3)

# Laptop Silver Voxel di tengah-kanan meja (utuh dari alas hingga puncak layar)
# Alas keyboard laptop
d.rounded_rectangle([340, 142, 575, 154], radius=4, fill=(175, 184, 196, 255), outline=(120, 130, 145, 255), width=2)
# Punggung layar laptop menghadap kamera
d.rounded_rectangle([385, 32, 565, 145], radius=10, fill=(215, 222, 232, 255), outline=(135, 145, 160, 255), width=4)
# Bingkai dalam layar & emblem kotak kecil
d.rounded_rectangle([395, 42, 555, 135], radius=6, fill=(228, 234, 242, 255))
d.rounded_rectangle([463, 76, 487, 100], radius=4, fill=(165, 178, 196, 255))

# Cangkir putih di sebelah kanan meja
d.rounded_rectangle([675, 92, 732, 152], radius=8, fill=(248, 250, 252, 255), outline=(160, 172, 188, 255), width=3)
d.rounded_rectangle([730, 106, 746, 138], radius=5, outline=(160, 172, 188, 255), width=4)
d.rectangle([693, 112, 714, 133], fill=(95, 155, 225, 255))

# Buku tipis di samping cangkir
d.rounded_rectangle([752, 136, 815, 152], radius=4, fill=(65, 125, 205, 255), outline=(45, 90, 155, 255), width=2)

prop_out = os.path.join(PROP_DIR, "prop_meja_dan_laptop_statis.png")
desk.save(prop_out)

# B. Salin 4 pose karakter asli TANPA meja (100% bersih tanpa artefak potongan) untuk pose di balik meja
clean_char_sources = [
    ("mang_kecon_06_poses_desk_action_05.png", "char_duduk_01_bicara.png"),
    ("mang_kecon_06_poses_desk_action_07.png", "char_duduk_02_ketik.png"),
    ("mang_kecon_05_expressions_turn_01.png", "char_duduk_03_senyum.png"),
    ("mang_kecon_06_poses_desk_action_08.png", "char_duduk_04_jelaskan.png"),
]

for src_name, dst_name in clean_char_sources:
    src_p = os.path.join(RAW_DIR, src_name)
    if os.path.exists(src_p):
        shutil.copy2(src_p, os.path.join(CHAR_DIR, dst_name))

print("[OK] Meja & Laptop Voxel bersih + 4 sprite karakter tanpa artefak berhasil dibuat!")
