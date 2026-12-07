import os
import re
import glob
import json
import math
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

with open(r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\config.json", "r", encoding="utf-8-sig") as f:
    cfg = json.load(f)

BASE_DIR = cfg["project_dir"]
CHAR_ROOT = cfg["char_sprites_dir"]
OFF_BG = os.path.join(cfg["office_bg_dir"], "office_room_empty.png")
OFF_SPR = cfg["office_sprites_dir"]
TEMP_DIR = os.path.join(BASE_DIR, "render", "temp")
SRT_PATH = os.path.join(BASE_DIR, "audio", "narasi.srt")
META_PATH = os.path.join(BASE_DIR, "audio", "struktur_babak.json")
os.makedirs(TEMP_DIR, exist_ok=True)

def get_font(size, bold=True):
    for p in [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def draw_rounded_box(draw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def srt_time_to_sec(time_str):
    h, m, s_ms = time_str.strip().split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0

def parse_srt(srt_path):
    with open(srt_path, "r", encoding="utf-8-sig") as f:
        content = f.read().strip()
    blocks = re.split(r'\n\s*\n', content)
    entries = []
    for block in blocks:
        lines = block.strip().splitlines()
        if len(lines) >= 3:
            m = re.match(r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})', lines[1])
            if m:
                entries.append({
                    "start": srt_time_to_sec(m.group(1)),
                    "end": srt_time_to_sec(m.group(2)),
                    "text": " ".join(lines[2:]).strip()
                })
    return entries

def summarize_point(text, max_len=28):
    t = re.sub(r'[.,!?":;]+$', '', text.strip())
    if len(t) <= max_len:
        return t
    words = t.split()
    out = []
    for w in words:
        if len(" ".join(out + [w])) <= max_len:
            out.append(w)
        else:
            break
    stop_tail = {"dan", "atau", "yang", "untuk", "dengan", "dari", "di", "ke", "pada", "satu", "oleh"}
    while len(out) > 2 and out[-1].lower() in stop_tail:
        out.pop()
    return " ".join(out)

def make_dynamic_pill(babak_title):
    pill = Image.new("RGBA", (820, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    draw_rounded_box(d, [10, 10, 810, 70], 30, fill=(38, 28, 22, 235), outline=(255, 235, 210, 110), width=2)
    label = summarize_point(babak_title, 38).upper()
    d.text((410, 40), label, fill=(255, 248, 238, 255), font=get_font(25, True), anchor="mm")
    return pill

def make_dynamic_window_card(judul_utama, babak_title, poin_list, active_idx):
    win = Image.new("RGBA", (920, 440), (0, 0, 0, 0))
    d = ImageDraw.Draw(win)
    draw_rounded_box(d, [16, 20, 908, 430], 26, fill=(25, 18, 12, 45))
    draw_rounded_box(d, [10, 10, 900, 420], 26, fill=(255, 252, 247, 248), outline=(228, 214, 196, 255), width=3)
    d.rectangle([14, 14, 896, 60], fill=(246, 238, 226, 255))
    for idx, col in enumerate([(235, 95, 75, 255), (242, 185, 65, 255), (72, 185, 95, 255)]):
        d.ellipse([34 + idx*26, 28, 50 + idx*26, 44], fill=col)

    d.text((460, 37), summarize_point(judul_utama, 44).upper(), fill=(92, 72, 54, 255), font=get_font(19, True), anchor="mm")

    draw_rounded_box(d, [38, 82, 395, 392], 18, fill=(252, 246, 236, 255), outline=(232, 216, 194, 255), width=2)
    babak_lines = textwrap.wrap(babak_title.upper(), width=15)
    start_by = 175 if len(babak_lines) == 1 else 155
    for bi, bline in enumerate(babak_lines[:2]):
        d.text((216, start_by + bi * 38), bline, fill=(120, 68, 32, 255), font=get_font(28, True), anchor="mm")

    draw_rounded_box(d, [68, 290, 365, 342], 13, fill=(217, 119, 54, 255))
    d.text((216, 316), "MANG KECON", fill=(255, 255, 255, 255), font=get_font(21, True), anchor="mm")

    for row in range(min(3, len(poin_list))):
        y0 = 86 + row * 102
        is_curr = (row == active_idx)
        bg_c = (254, 243, 228, 255) if is_curr else (250, 247, 242, 255)
        bd_c = (217, 119, 54, 255) if is_curr else (228, 218, 204, 255)
        draw_rounded_box(d, [420, y0, 870, y0 + 84], 16, fill=bg_c, outline=bd_c, width=3)
        circle_c = (34, 175, 85, 255) if row <= active_idx else (168, 156, 142, 255)
        d.ellipse([442, y0 + 23, 480, y0 + 61], fill=circle_c)
        d.line([(452, y0 + 42), (459, y0 + 50), (470, y0 + 34)], fill=(255, 255, 255, 255), width=4)
        short_p = summarize_point(poin_list[row], 27)
        d.text((498, y0 + 42), short_p, fill=(48, 38, 28, 255), font=get_font(22, True), anchor="lm")
    return win

def make_karaoke_subtitle(text, progress_ratio):
    words = text.split()
    if not words:
        return Image.new("RGBA", (940, 120), (0, 0, 0, 0))

    lines = textwrap.wrap(text, width=34)
    if len(lines) > 2:
        mid = len(words) // 2
        if progress_ratio < 0.5:
            words = words[:mid]
            local_prog = progress_ratio * 2.0
        else:
            words = words[mid:]
            local_prog = (progress_ratio - 0.5) * 2.0
        lines = textwrap.wrap(" ".join(words), width=34)
    else:
        local_prog = progress_ratio

    box_h = 112 if len(lines) == 1 else 156
    sub = Image.new("RGBA", (940, box_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sub)
    draw_rounded_box(d, [10, 10, 930, box_h - 10], 28, fill=(255, 252, 247, 246), outline=(225, 212, 194, 255), width=3)

    font = get_font(32, True)
    all_disp_words = [w for line in lines for w in line.split()]
    active_word_idx = min(len(all_disp_words) - 1, int(local_prog * len(all_disp_words)))

    word_counter = 0
    start_y = 56 if len(lines) == 1 else 52
    line_gap = 50

    for l_idx, line in enumerate(lines):
        l_words = line.split()
        word_widths = [d.textbbox((0, 0), w, font=font)[2] for w in l_words]
        space_w = 13
        total_w = sum(word_widths) + space_w * max(0, len(l_words) - 1)
        curr_x = (940 - total_w) // 2
        cy = start_y + l_idx * line_gap

        for i, w in enumerate(l_words):
            ww = word_widths[i]
            if word_counter == active_word_idx:
                draw_rounded_box(d, [curr_x - 9, cy - 25, curr_x + ww + 9, cy + 25], 12, fill=(255, 224, 92, 255))
            d.text((curr_x, cy), w, fill=(32, 24, 18, 255), font=font, anchor="lm")
            curr_x += ww + space_w
            word_counter += 1
    return sub

def load_sv(path, max_w, max_h, canvas_size=None):
    im = Image.open(path).convert("RGBA")
    sc = min(max_w / im.width, max_h / im.height)
    nw, nh = int(im.width * sc), int(im.height * sc)
    res = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if canvas_size:
        cw, ch = canvas_size
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        c.alpha_composite(res, ((cw - nw) // 2, ch - nh))
        return c
    return res

def make_shadow(w, h):
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([0, 0, w, h], fill=(35, 22, 12, 65))
    return sh.filter(ImageFilter.GaussianBlur(radius=12))

def blend_poses(p1, p2, alpha):
    if p1 is None or alpha >= 1.0:
        return p2
    return Image.blend(p1, p2, max(0.0, min(1.0, alpha)))

def build_office_scene_base():
    """Merakit ruang kantor isometrik hangat sesuai video referensi."""
    raw_room = Image.open(OFF_BG).convert("RGBA")
    room_scaled = raw_room.resize((1920, 1080), Image.Resampling.LANCZOS)
    room_crop = room_scaled.crop((380, 0, 1460, 1080))  # 1080x1080 fokus jendela kiri & dinding kanan

    base = Image.new("RGBA", (1080, 1920), (235, 222, 204, 255))
    base.alpha_composite(room_crop, (0, 560))
    floor_ext = room_crop.crop((0, 960, 1080, 1080)).resize((1080, 320), Image.Resampling.LANCZOS)
    base.alpha_composite(floor_ext, (0, 1620))

    # Properti dinding & sudut ruangan sesuai video referensi
    rak_dinding = load_sv(os.path.join(OFF_SPR, "rak_dinding.png"), 270, 130)
    monstera = load_sv(os.path.join(OFF_SPR, "tanaman_monstera.png"), 220, 310)
    pohon_pojok = load_sv(os.path.join(OFF_SPR, "tanaman_pohon_pojok.png"), 290, 490)
    lukisan = load_sv(os.path.join(OFF_SPR, "lukisan_dinding.png"), 190, 280)
    rak_buku = load_sv(os.path.join(OFF_SPR, "rak_buku.png"), 240, 460)
    lidah_mertua = load_sv(os.path.join(OFF_SPR, "tanaman_lidah_mertua.png"), 150, 320)

    base.alpha_composite(rak_dinding, (30, 810))
    base.alpha_composite(monstera, (35, 1130))
    base.alpha_composite(pohon_pojok, (475, 920))
    base.alpha_composite(lukisan, (640, 740))
    base.alpha_composite(rak_buku, (815, 920))
    base.alpha_composite(lidah_mertua, (925, 1180))
    return base

def main():
    fps = cfg["fps"]
    srt_entries = parse_srt(SRT_PATH)
    if not srt_entries:
        raise RuntimeError("File narasi.srt kosong atau tidak ditemukan.")

    meta = {"judul_utama": "PERKENALAN MANG KECON", "babak": [{"start": 0.0, "end": 60.0, "title": "PERKENALAN"}]}
    if os.path.exists(META_PATH):
        with open(META_PATH, "r", encoding="utf-8") as mf:
            meta = json.load(mf)

    judul_utama = meta.get("judul_utama", "PERKENALAN MANG KECON")
    babak_list = meta.get("babak") or [{"start": 0.0, "end": 60.0, "title": "PERKENALAN"}]

    total_sec = srt_entries[-1]["end"] + 0.6
    total_frames = int(math.ceil(total_sec * fps))
    meta_max_end = max([b.get("end", 60.0) for b in babak_list]) or 60.0
    time_scale = total_sec / meta_max_end if meta_max_end > 0 else 1.0

    office_bg_wide = build_office_scene_base()
    # Latar slightly blurred untuk mode Close-Up / Depth-of-Field seperti detik 00:11-00:14 referensi
    office_bg_dof = office_bg_wide.filter(ImageFilter.GaussianBlur(radius=4))

    kursi = load_sv(os.path.join(OFF_SPR, "kursi_kantor.png"), 255, 385)
    meja = load_sv(os.path.join(OFF_SPR, "meja_kerja.png"), 580, 420)
    laptop = load_sv(os.path.join(OFF_SPR, "laptop.png"), 235, 220)
    mug = load_sv(os.path.join(OFF_SPR, "mug.png"), 95, 105)
    buku = load_sv(os.path.join(OFF_SPR, "tumpukan_buku.png"), 195, 135)
    pensil = load_sv(os.path.join(OFF_SPR, "tempat_pensil.png"), 105, 135)

    # Muat seluruh seri karakter baru
    walk_poses = [
        load_sv(p, 410, 610, (440, 630))
        for p in sorted(glob.glob(os.path.join(CHAR_ROOT, "poses_walk_run", "*.png")))
        if Image.open(p).width <= 145
    ]
    turn_poses = [
        load_sv(p, 410, 620, (440, 640))
        for p in sorted(glob.glob(os.path.join(CHAR_ROOT, "turnaround", "*.png")))
    ]
    # Pose berdiri menyapa & berbicara ramah (dari expressions & turnaround)
    wave_greet_poses = [
        load_sv(p, 430, 560, (460, 600))
        for p in sorted(glob.glob(os.path.join(CHAR_ROOT, "expressions", "*.png")))[:8]
    ]
    # Pose close-up hangat (zoom-in lembut)
    closeup_poses = [
        load_sv(p, 560, 720, (600, 760))
        for p in sorted(glob.glob(os.path.join(CHAR_ROOT, "expressions", "*.png")))[:10]
    ]
    # Pose duduk bekerja di meja (100% terpisah dari meja & laptop)
    sit_poses = [
        load_sv(p, 380, 540, (420, 560))
        for p in sorted(glob.glob(os.path.join(CHAR_ROOT, "poses_action_sit", "*.png")))
    ]

    sh_desk = make_shadow(600, 48)
    sh_char = make_shadow(280, 44)
    FLOOR_Y = 1495

    all_phrases = [e["text"] for e in srt_entries]
    cached_seg_idx = -1
    cached_babak_idx = -1
    cached_pill = None
    cached_win = None
    babak_start_frame = 1

    prev_pose = None
    curr_pose = None
    trans_frame = 0
    TRANS_LEN = 10

    print(f"Merender {total_frames} frame ({total_sec:.1f} dtk) dengan koreografi Soft Voxel referensi...")

    for frame in range(1, total_frames + 1):
        t = (frame - 1) / fps
        active_seg = None
        seg_idx = 0
        for idx, entry in enumerate(srt_entries):
            if entry["start"] <= t <= entry["end"]:
                active_seg = entry
                seg_idx = idx
                break
        if active_seg is None:
            for idx, entry in enumerate(srt_entries):
                if t < entry["start"]:
                    seg_idx = max(0, idx - 1)
                    break
            else:
                seg_idx = len(srt_entries) - 1

        scaled_t = t / time_scale
        babak_idx = 0
        for bi, b_info in enumerate(babak_list):
            if scaled_t >= b_info["start"]:
                babak_idx = bi

        if babak_idx != cached_babak_idx:
            cached_babak_idx = babak_idx
            babak_start_frame = frame
            prev_pose = None
            curr_pose = None

        babak_aktif = babak_list[babak_idx]["title"]

        if seg_idx != cached_seg_idx or babak_idx != cached_babak_idx:
            cached_seg_idx = seg_idx
            win_start = min(max(0, len(all_phrases) - 3), (seg_idx // 3) * 3)
            poin_slice = all_phrases[win_start : win_start + 3]
            cached_pill = make_dynamic_pill(babak_aktif)
            cached_win = make_dynamic_window_card(judul_utama, babak_aktif, poin_slice, seg_idx - win_start)

        frames_in_babak = frame - babak_start_frame
        breath_y = math.sin(t * 2.6) * 2.0
        nod_y = (math.sin(t * 10.0) * 1.5) if active_seg else 0.0
        smooth_y = int(round(breath_y + nod_y))

        # Koordinat meja kerja & kursi di tengah ruangan (100% statis pada mode wide)
        mx, my = 275, FLOOR_Y - meja.height + 15
        kx, ky = 575, FLOOR_Y - kursi.height - 25

        def draw_desk_set(target_canvas):
            target_canvas.alpha_composite(sh_desk, (mx - 10, FLOOR_Y - 8))
            target_canvas.alpha_composite(meja, (mx, my))
            target_canvas.alpha_composite(laptop, (mx + 145, my - 125))
            target_canvas.alpha_composite(pensil, (mx + 65, my - 65))
            target_canvas.alpha_composite(buku, (mx + 355, my - 50))
            target_canvas.alpha_composite(mug, (mx + 440, my - 72))

        # ======================================================================
        # KOREOGRAFI 4 BABAK SESUAI VIDEO REFERENSI:
        # Babak 0: Berjalan masuk dari kiri -> Berputar menghadap kamera -> Melambai menyapa
        # Babak 1: Medium Close-Up (Push-in halus + latar DoF blur) berbicara ramah
        # Babak 2: Duduk di kursi kerja di balik meja & laptop statis
        # Babak 3: Berdiri kembali di depan meja menyapa & melambai penutup
        # ======================================================================
        mode = babak_idx % 4

        if mode == 0:
            canvas = office_bg_wide.copy()
            canvas.alpha_composite(kursi, (kx, ky))
            draw_desk_set(canvas)

            WALK_LEN = 54
            TURN_LEN = 18
            if frames_in_babak < WALK_LEN and walk_poses:
                raw_p = frames_in_babak / float(WALK_LEN)
                ease_p = 1.0 - pow(1.0 - raw_p, 3)
                wx = int(110 + ease_p * 230)
                step_bob = int(abs(math.sin(raw_p * math.pi * 4)) * -5)
                wf = walk_poses[(frames_in_babak // 5) % len(walk_poses)]
                canvas.alpha_composite(sh_char, (wx + 80, FLOOR_Y + 5))
                canvas.alpha_composite(wf, (wx, FLOOR_Y - wf.height + 22 + step_bob))
            elif frames_in_babak < (WALK_LEN + TURN_LEN) and turn_poses:
                tp_idx = min(len(turn_poses) - 1, int(((frames_in_babak - WALK_LEN) / float(TURN_LEN)) * len(turn_poses)))
                tf = turn_poses[tp_idx]
                canvas.alpha_composite(sh_char, (340 + 80, FLOOR_Y + 5))
                canvas.alpha_composite(tf, (340, FLOOR_Y - tf.height + 22))
            else:
                target = wave_greet_poses[seg_idx % len(wave_greet_poses)]
                if curr_pose is not target:
                    prev_pose = curr_pose
                    curr_pose = target
                    trans_frame = 0
                trans_frame += 1
                blended = blend_poses(prev_pose, curr_pose, trans_frame / float(TRANS_LEN))
                canvas.alpha_composite(sh_char, (330 + 90, FLOOR_Y + 5))
                canvas.alpha_composite(blended, (330, FLOOR_Y - blended.height + 22 + smooth_y))

        elif mode == 1:
            # Medium Close-Up dengan latar belakang DoF blur lembut seperti detik 00:11-00:14 referensi
            canvas = office_bg_dof.copy()
            desk_blur = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            desk_blur.alpha_composite(kursi, (kx, ky))
            draw_desk_set(desk_blur)
            canvas.alpha_composite(desk_blur.filter(ImageFilter.GaussianBlur(radius=3)), (0, 35))

            target = closeup_poses[seg_idx % len(closeup_poses)]
            if curr_pose is not target:
                prev_pose = curr_pose
                curr_pose = target
                trans_frame = 0
            trans_frame += 1
            blended = blend_poses(prev_pose, curr_pose, trans_frame / float(TRANS_LEN))
            canvas.alpha_composite(blended, ((1080 - blended.width) // 2, FLOOR_Y - blended.height + 75 + smooth_y))

        elif mode == 2:
            # Duduk di kursi kantor di balik meja & laptop statis
            canvas = office_bg_wide.copy()
            canvas.alpha_composite(kursi, (445, FLOOR_Y - kursi.height - 20))

            target = sit_poses[seg_idx % len(sit_poses)]
            if curr_pose is not target:
                prev_pose = curr_pose
                curr_pose = target
                trans_frame = 0
            trans_frame += 1
            blended = blend_poses(prev_pose, curr_pose, trans_frame / float(TRANS_LEN))
            canvas.alpha_composite(blended, (365, FLOOR_Y - blended.height - 5 + smooth_y))

            # Meja kerja & laptop statis di depan karakter
            draw_desk_set(canvas)

        else:
            # Babak Penutup: Berdiri kembali di depan meja & melambai ramah
            canvas = office_bg_wide.copy()
            canvas.alpha_composite(kursi, (kx, ky))
            draw_desk_set(canvas)

            target = wave_greet_poses[seg_idx % len(wave_greet_poses)]
            if curr_pose is not target:
                prev_pose = curr_pose
                curr_pose = target
                trans_frame = 0
            trans_frame += 1
            blended = blend_poses(prev_pose, curr_pose, trans_frame / float(TRANS_LEN))
            canvas.alpha_composite(sh_char, (330 + 90, FLOOR_Y + 5))
            canvas.alpha_composite(blended, (330, FLOOR_Y - blended.height + 22 + smooth_y))

        # UI Atas & Subtitle Bawah
        canvas.alpha_composite(cached_pill, ((1080 - cached_pill.width) // 2, 125))
        canvas.alpha_composite(cached_win, ((1080 - cached_win.width) // 2, 220))

        if active_seg:
            dur = max(0.1, active_seg["end"] - active_seg["start"])
            prog = min(1.0, max(0.0, (t - active_seg["start"]) / dur))
            sub_img = make_karaoke_subtitle(active_seg["text"], prog)
        else:
            sub_img = make_karaoke_subtitle(all_phrases[seg_idx], 1.0)
        canvas.alpha_composite(sub_img, ((1080 - sub_img.width) // 2, 1525))

        out_path = os.path.join(TEMP_DIR, f"frame_{frame:04d}.jpg")
        canvas.convert("RGB").save(out_path, quality=92)

    print("Selesai! Sistem render Soft Voxel 4 Babak siap untuk narasi perkenalan 60 detik.")

if __name__ == "__main__":
    main()
