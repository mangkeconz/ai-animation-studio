import os
import shutil
import glob
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
ELEM_DIR = os.path.join(BASE_DIR, "assets", "elements")
SPRITE_SRC = os.path.join(BASE_DIR, "assets", "sprites_transparent")

def get_font(size, bold=True):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def draw_rounded_box(draw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

# ==============================================================================
# 1. GENERATE ELEMEN BACKGROUND STUDIO (1080x1920)
# ==============================================================================
def build_backgrounds():
    bg_dir = os.path.join(ELEM_DIR, "backgrounds")
    
    # A. Studio Siang (Krem Hangat + Lantai Kayu + Garis Dinding)
    img_day = Image.new("RGBA", (1080, 1920), (242, 238, 230, 255))
    d = ImageDraw.Draw(img_day)
    # Panel garis dinding vertikal halus
    for x in range(80, 1000, 70):
        d.rectangle([x, 120, x + 32, 1360], fill=(232, 226, 214, 255))
    # Lantai kayu terang
    d.rectangle([0, 1360, 1080, 1920], fill=(214, 186, 150, 255))
    for y in range(1380, 1920, 45):
        d.line([(0, y), (1080, y)], fill=(198, 168, 132, 255), width=3)
    img_day.save(os.path.join(bg_dir, "bg_studio_siang.png"))

    # B. Studio Malam (Gelap Biru-Ungu Ambient + Jendela Hangat)
    img_night = Image.new("RGBA", (1080, 1920), (28, 32, 48, 255))
    d = ImageDraw.Draw(img_night)
    # Jendela blind di kanan atas
    draw_rounded_box(d, [640, 280, 980, 820], 20, fill=(45, 52, 74, 255), outline=(70, 80, 105, 255), width=6)
    for y in range(310, 800, 38):
        d.line([(655, y), (965, y)], fill=(85, 96, 125, 255), width=8)
    # Lantai gelap
    d.rectangle([0, 1360, 1080, 1920], fill=(20, 23, 35, 255))
    img_night.save(os.path.join(bg_dir, "bg_studio_malam.png"))

    # C. Studio Biru Pastel (Clean Presentation)
    img_blue = Image.new("RGBA", (1080, 1920), (222, 236, 250, 255))
    d = ImageDraw.Draw(img_blue)
    d.rectangle([0, 1360, 1080, 1920], fill=(200, 220, 242, 255))
    img_blue.save(os.path.join(bg_dir, "bg_studio_biru.png"))

# ==============================================================================
# 2. GENERATE ELEMEN PROPERTI (MEJA LAPTOP, PAPAN PRESENTASI, TANAMAN HIAS)
# ==============================================================================
def build_props():
    prop_dir = os.path.join(ELEM_DIR, "props")

    # A. Meja Kerja Kayu + Laptop + Buku + Cangkir (920x420)
    desk = Image.new("RGBA", (920, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(desk)
    # Kaki meja
    d.rectangle([90, 230, 125, 410], fill=(150, 110, 72, 255))
    d.rectangle([795, 230, 830, 410], fill=(150, 110, 72, 255))
    # Daun meja
    draw_rounded_box(d, [30, 195, 890, 235], 12, fill=(212, 170, 120, 255), outline=(175, 135, 90, 255), width=3)
    # Laptop Silver
    draw_rounded_box(d, [300, 85, 490, 195], 10, fill=(205, 212, 220, 255), outline=(150, 160, 170, 255), width=4)
    d.rectangle([280, 188, 510, 198], fill=(160, 168, 178, 255))
    # Tumpukan 2 Buku
    draw_rounded_box(d, [545, 165, 650, 195], 6, fill=(75, 135, 215, 255))
    draw_rounded_box(d, [555, 140, 640, 165], 6, fill=(235, 240, 248, 255))
    # Cangkir Putih
    draw_rounded_box(d, [685, 148, 735, 195], 8, fill=(248, 250, 252, 255), outline=(200, 208, 216, 255), width=3)
    desk.save(os.path.join(prop_dir, "prop_meja_laptop.png"))

    # B. Papan Presentasi / Easel Kanan Belakang (440x520)
    board = Image.new("RGBA", (440, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(board)
    # Kaki penyangga hitam
    d.line([(130, 320), (95, 510)], fill=(45, 52, 68, 255), width=14)
    d.line([(310, 320), (345, 510)], fill=(45, 52, 68, 255), width=14)
    # Papan putih berbingkai biru gelap
    draw_rounded_box(d, [20, 20, 420, 340], 22, fill=(255, 255, 255, 255), outline=(45, 55, 80, 255), width=10)
    # Header bar di dalam papan
    draw_rounded_box(d, [45, 45, 395, 95], 12, fill=(235, 242, 252, 255))
    d.text((70, 58), "POIN MATERI", fill=(35, 65, 120, 255), font=get_font(24, True))
    # Kotak ilustrasi warna-warni di papan
    colors = [(95, 185, 245, 255), (250, 195, 75, 255), (105, 210, 150, 255), (245, 115, 115, 255)]
    for i, c in enumerate(colors):
        draw_rounded_box(d, [55 + i*85, 130, 125 + i*85, 210], 12, fill=c)
    d.rectangle([55, 240, 385, 262], fill=(220, 228, 238, 255))
    d.rectangle([55, 280, 295, 302], fill=(220, 228, 238, 255))
    board.save(os.path.join(prop_dir, "prop_papan_presentasi.png"))

    # C. Tanaman Hias Sudut Ruangan (240x380)
    plant = Image.new("RGBA", (240, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(plant)
    # Pot putih
    draw_rounded_box(d, [65, 250, 175, 370], 18, fill=(245, 245, 245, 255), outline=(210, 210, 210, 255), width=4)
    # Daun hijau voxel
    d.ellipse([45, 110, 145, 255], fill=(95, 175, 105, 255))
    d.ellipse([95, 90, 195, 255], fill=(75, 155, 85, 255))
    d.ellipse([75, 50, 165, 220], fill=(115, 195, 120, 255))
    plant.save(os.path.join(prop_dir, "prop_tanaman_hias.png"))

# ==============================================================================
# 3. GENERATE ELEMEN KARTU UI & BROWSER OVERLAY (TEMPLATE SIAP PAKAI)
# ==============================================================================
def build_ui_cards():
    ui_dir = os.path.join(ELEM_DIR, "ui_cards")

    # A. Top Pill Header (680x84)
    pill = Image.new("RGBA", (680, 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    draw_rounded_box(d, [10, 10, 670, 74], 32, fill=(25, 30, 42, 245), outline=(255, 255, 255, 80), width=2)
    d.text((340, 42), "JUDUL BABAK CERITA", fill=(255, 255, 255, 255), font=get_font(28, True), anchor="mm")
    pill.save(os.path.join(ui_dir, "ui_top_pill_header.png"))

    # B. Jendela Browser / Aplikasi Floating (920x520)
    win = Image.new("RGBA", (920, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(win)
    # Shadow lembut
    draw_rounded_box(d, [18, 22, 908, 508], 28, fill=(15, 23, 42, 45))
    # Badan jendela putih
    draw_rounded_box(d, [10, 10, 900, 496], 28, fill=(255, 255, 255, 252), outline=(210, 220, 235, 255), width=4)
    # Title bar macOS style
    d.rectangle([14, 14, 896, 68], fill=(242, 246, 252, 255))
    for idx, col in enumerate([(255, 95, 86, 255), (255, 189, 46, 255), (39, 201, 63, 255)]):
        d.ellipse([36 + idx*28, 32, 54 + idx*28, 50], fill=col)
    # Area konten & progress bar hijau
    draw_rounded_box(d, [45, 95, 430, 455], 20, fill=(245, 249, 255, 255), outline=(220, 230, 245, 255), width=3)
    draw_rounded_box(d, [75, 340, 400, 395], 14, fill=(34, 197, 94, 255))
    d.text((237, 367), "✓ SELESAI / AKTIF", fill=(255, 255, 255, 255), font=get_font(22, True), anchor="mm")
    # Kartu poin di sisi kanan jendela
    for row in range(3):
        y0 = 105 + row * 115
        draw_rounded_box(d, [460, y0, 865, y0 + 95], 18, fill=(248, 250, 253, 255), outline=(215, 225, 240, 255), width=3)
        d.ellipse([485, y0 + 27, 525, y0 + 67], fill=(34, 197, 94, 255))
        d.text((505, y0 + 47), "✓", fill=(255, 255, 255, 255), font=get_font(24, True), anchor="mm")
        d.text((545, y0 + 47), f"Poin Penjelasan #{row+1}", fill=(30, 41, 59, 255), font=get_font(24, True), anchor="lm")
    win.save(os.path.join(ui_dir, "ui_window_card.png"))

    # C. Kartu Checklist Poin (860x420)
    chk = Image.new("RGBA", (860, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(chk)
    draw_rounded_box(d, [10, 10, 850, 410], 28, fill=(255, 255, 255, 250), outline=(215, 225, 240, 255), width=4)
    for row in range(4):
        y0 = 35 + row * 90
        draw_rounded_box(d, [35, y0, 825, y0 + 72], 16, fill=(244, 248, 254, 255))
        d.ellipse([765, y0 + 16, 805, y0 + 56], fill=(34, 197, 94, 255))
        d.text((785, y0 + 36), "✓", fill=(255, 255, 255, 255), font=get_font(22, True), anchor="mm")
        d.text((60, y0 + 36), f"Langkah / Poin Utama {row+1}", fill=(30, 41, 59, 255), font=get_font(25, True), anchor="lm")
    chk.save(os.path.join(ui_dir, "ui_checklist_card.png"))

    # D. Kapsul Subtitle Karaoke (820x110)
    sub = Image.new("RGBA", (820, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(sub)
    draw_rounded_box(d, [10, 10, 810, 100], 28, fill=(255, 255, 255, 248), outline=(220, 225, 235, 255), width=3)
    draw_rounded_box(d, [260, 22, 460, 88], 16, fill=(255, 230, 77, 255))
    d.text((410, 55), "contoh highlight subtitle", fill=(20, 25, 35, 255), font=get_font(34, True), anchor="mm")
    sub.save(os.path.join(ui_dir, "ui_subtitle_karaoke_template.png"))

# ==============================================================================
# 4. SALIN & ORGANISIR SPRITE KARAKTER MANG KECON KE FOLDER ELEMEN
# ==============================================================================
def organize_character_sprites():
    char_dir = os.path.join(ELEM_DIR, "character_poses")
    mapping = {
        "mang_kecon_06_poses_desk_action_01.png": "pose_01_meja_bicara.png",
        "mang_kecon_06_poses_desk_action_02.png": "pose_02_meja_ketik.png",
        "mang_kecon_06_poses_desk_action_03.png": "pose_03_meja_senyum.png",
        "mang_kecon_06_poses_desk_action_04.png": "pose_04_meja_jelaskan.png",
        "mang_kecon_06_poses_desk_action_05.png": "pose_05_berdiri_sapa.png",
        "mang_kecon_06_poses_desk_action_06.png": "pose_06_meja_angkat_tangan.png",
        "mang_kecon_06_poses_desk_action_07.png": "pose_07_berdiri_tunjuk.png",
        "mang_kecon_06_poses_desk_action_08.png": "pose_08_berdiri_senang.png",
        "mang_kecon_06_poses_desk_action_09.png": "pose_09_berdiri_antusias.png",
        "mang_kecon_05_expressions_turn_01.png": "pose_10_berdiri_netral.png",
        "mang_kecon_05_expressions_turn_02.png": "pose_11_berdiri_bicara.png",
        "mang_kecon_05_expressions_turn_03.png": "pose_12_berdiri_kaget.png",
    }
    copied = 0
    for src_name, dst_name in mapping.items():
        src_path = os.path.join(SPRITE_SRC, src_name)
        if os.path.exists(src_path):
            shutil.copy2(src_path, os.path.join(char_dir, dst_name))
            copied += 1
    return copied

# ==============================================================================
# 5. TES & REVISI KOMPOSISI LENGKAP (GENERATE COMPOSITE TEST FRAME)
# ==============================================================================
def test_and_verify():
    build_backgrounds()
    build_props()
    build_ui_cards()
    n_char = organize_character_sprites()

    # Susun 1 frame uji coba lengkap (1080x1920) untuk memastikan semua elemen pas & tidak bertabrakan
    canvas = Image.open(os.path.join(ELEM_DIR, "backgrounds", "bg_studio_siang.png")).convert("RGBA")

    # 1. Tanaman hias di sudut kiri & kanan belakang
    plant = Image.open(os.path.join(ELEM_DIR, "props", "prop_tanaman_hias.png")).convert("RGBA")
    canvas.alpha_composite(plant, (20, 1020))
    canvas.alpha_composite(plant, (820, 1020))

    # 2. Top Pill Header di atas
    pill = Image.open(os.path.join(ELEM_DIR, "ui_cards", "ui_top_pill_header.png")).convert("RGBA")
    canvas.alpha_composite(pill, ((1080 - pill.width)//2, 140))

    # 3. Kartu Window UI di area atas-tengah
    win = Image.open(os.path.join(ELEM_DIR, "ui_cards", "ui_window_card.png")).convert("RGBA")
    canvas.alpha_composite(win, ((1080 - win.width)//2, 245))

    # 4. Karakter Mang Kecon (skala 3.2x agar tajam & utuh seluruh meja dengan margin kiri-kanan)
    char_file = os.path.join(ELEM_DIR, "character_poses", "pose_01_meja_bicara.png")
    if os.path.exists(char_file):
        char_img = Image.open(char_file).convert("RGBA")
        # Hitung skala agar lebar maksimal 880px (menyisakan 100px margin kiri & 100px margin kanan)
        scale = min(880 / char_img.width, 680 / char_img.height)
        new_w = int(char_img.width * scale)
        new_h = int(char_img.height * scale)
        char_resized = char_img.resize((new_w, new_h), Image.Resampling.NEAREST)
        canvas.alpha_composite(char_resized, ((1080 - new_w)//2, 1440 - new_h))

    # 5. Subtitle Karaoke di bawah karakter
    sub = Image.open(os.path.join(ELEM_DIR, "ui_cards", "ui_subtitle_karaoke_template.png")).convert("RGBA")
    canvas.alpha_composite(sub, ((1080 - sub.width)//2, 1500))

    test_out = os.path.join(BASE_DIR, "render", "test_komposisi_lengkap.png")
    canvas.save(test_out)

    # Audit otomatis semua file
    total_files = len(glob.glob(os.path.join(ELEM_DIR, "**", "*.png"), recursive=True))
    print(f"SUKSES! Total {total_files} file sprite elemen siap di: {ELEM_DIR}")
    print(f"- Backgrounds : 3 file")
    print(f"- Props       : 3 file")
    print(f"- UI Cards    : 4 file")
    print(f"- Character   : {n_char} file pose Mang Kecon")
    print(f"Hasil uji komposisi tersimpan di: {test_out}")

if __name__ == "__main__":
    test_and_verify()
