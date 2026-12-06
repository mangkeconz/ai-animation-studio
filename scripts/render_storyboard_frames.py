import os
import re
import json
import math
import textwrap
from PIL import Image, ImageDraw, ImageFont

with open(r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\config.json", "r", encoding="utf-8-sig") as f:
    cfg = json.load(f)

BASE_DIR = cfg["project_dir"]
POSE_DIR = cfg["default_sprite_dir"]
PROP_DIR = cfg["default_props_dir"]
BG_DIR = cfg["default_bg_dir"]
TEMP_DIR = os.path.join(BASE_DIR, "render", "temp")
SRT_PATH = os.path.join(BASE_DIR, "audio", "narasi.srt")
META_PATH = os.path.join(BASE_DIR, "audio", "struktur_babak.json")
MANIFEST_PATH = os.path.join(POSE_DIR, "poses_manifest.json")
os.makedirs(TEMP_DIR, exist_ok=True)

def get_font(size, bold=True):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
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
    pill = Image.new("RGBA", (820, 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    draw_rounded_box(d, [10, 10, 810, 74], 32, fill=(25, 30, 42, 245), outline=(255, 255, 255, 90), width=2)
    label = summarize_point(babak_title, 38).upper()
    d.text((410, 42), label, fill=(255, 255, 255, 255), font=get_font(26, True), anchor="mm")
    return pill

def make_dynamic_easel(babak_title, highlight_phrase):
    board = Image.new("RGBA", (440, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(board)
    d.line([(130, 320), (95, 515)], fill=(45, 52, 68, 255), width=14)
    d.line([(310, 320), (345, 515)], fill=(45, 52, 68, 255), width=14)
    draw_rounded_box(d, [20, 20, 420, 340], 22, fill=(255, 255, 255, 255), outline=(45, 55, 80, 255), width=10)
    draw_rounded_box(d, [42, 42, 398, 92], 12, fill=(30, 58, 138, 255))
    d.text((220, 67), summarize_point(babak_title, 22).upper(), fill=(255, 255, 255, 255), font=get_font(20, True), anchor="mm")

    lines = textwrap.wrap(summarize_point(highlight_phrase, 54), width=20)[:3]
    for idx, ln in enumerate(lines):
        y_pos = 135 + idx * 42
        d.text((220, y_pos), ln, fill=(30, 41, 59, 255), font=get_font(23, True), anchor="mm")

    colors = [(59, 130, 246, 255), (34, 197, 94, 255), (245, 158, 11, 255)]
    for i, c in enumerate(colors):
        draw_rounded_box(d, [65 + i*108, 275, 155 + i*108, 305], 8, fill=c)
    return board

def make_dynamic_window_card(judul_utama, babak_title, poin_list, active_idx):
    win = Image.new("RGBA", (920, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(win)
    draw_rounded_box(d, [18, 22, 908, 488], 28, fill=(15, 23, 42, 45))
    draw_rounded_box(d, [10, 10, 900, 476], 28, fill=(255, 255, 255, 252), outline=(210, 220, 235, 255), width=4)
    d.rectangle([14, 14, 896, 66], fill=(242, 246, 252, 255))
    for idx, col in enumerate([(255, 95, 86, 255), (255, 189, 46, 255), (39, 201, 63, 255)]):
        d.ellipse([36 + idx*28, 31, 54 + idx*28, 49], fill=col)

    d.text((460, 40), summarize_point(judul_utama, 44).upper(), fill=(71, 85, 105, 255), font=get_font(20, True), anchor="mm")

    draw_rounded_box(d, [42, 92, 405, 440], 20, fill=(245, 249, 255, 255), outline=(220, 230, 245, 255), width=3)
    babak_lines = textwrap.wrap(babak_title.upper(), width=15)
    start_by = 195 if len(babak_lines) == 1 else 172
    for bi, bline in enumerate(babak_lines[:2]):
        d.text((223, start_by + bi * 42), bline, fill=(30, 58, 138, 255), font=get_font(30, True), anchor="mm")

    draw_rounded_box(d, [70, 325, 377, 382], 14, fill=(34, 197, 94, 255))
    d.text((223, 353), "MANG KECON", fill=(255, 255, 255, 255), font=get_font(22, True), anchor="mm")

    for row in range(min(3, len(poin_list))):
        y0 = 100 + row * 112
        is_curr = (row == active_idx)
        bg_c = (238, 246, 255, 255) if is_curr else (248, 250, 253, 255)
        bd_c = (59, 130, 246, 255) if is_curr else (215, 225, 240, 255)
        draw_rounded_box(d, [430, y0, 868, y0 + 92], 18, fill=bg_c, outline=bd_c, width=3)
        circle_c = (34, 197, 94, 255) if row <= active_idx else (148, 163, 184, 255)
        d.ellipse([452, y0 + 26, 492, y0 + 66], fill=circle_c)
        d.line([(463, y0 + 46), (470, y0 + 54), (482, y0 + 38)], fill=(255, 255, 255, 255), width=4)
        short_p = summarize_point(poin_list[row], 27)
        d.text((510, y0 + 46), short_p, fill=(30, 41, 59, 255), font=get_font(23, True), anchor="lm")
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

    box_h = 115 if len(lines) == 1 else 160
    sub = Image.new("RGBA", (940, box_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sub)
    draw_rounded_box(d, [10, 10, 930, box_h - 10], 30, fill=(255, 255, 255, 248), outline=(215, 222, 235, 255), width=3)

    font = get_font(33, True)
    all_disp_words = [w for line in lines for w in line.split()]
    active_word_idx = min(len(all_disp_words) - 1, int(local_prog * len(all_disp_words)))

    word_counter = 0
    start_y = 58 if len(lines) == 1 else 54
    line_gap = 52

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
                draw_rounded_box(d, [curr_x - 9, cy - 26, curr_x + ww + 9, cy + 26], 13, fill=(255, 230, 77, 255))
            d.text((curr_x, cy), w, fill=(20, 25, 35, 255), font=font, anchor="lm")
            curr_x += ww + space_w
            word_counter += 1
    return sub

def load_scaled(path, max_w, max_h):
    img = Image.open(path).convert("RGBA")
    scale = min(max_w / img.width, max_h / img.height)
    return img.resize((int(img.width * scale), int(img.height * scale)), Image.Resampling.NEAREST)

def main():
    fps = cfg["fps"]
    srt_entries = parse_srt(SRT_PATH)
    if not srt_entries:
        raise RuntimeError("File narasi.srt kosong atau tidak ditemukan.")

    meta = {"judul_utama": "MANG KECON STORY", "babak": [{"start": 0.0, "end": 60.0, "title": "CERITA UTAMA"}]}
    if os.path.exists(META_PATH):
        with open(META_PATH, "r", encoding="utf-8") as mf:
            meta = json.load(mf)

    with open(MANIFEST_PATH, "r", encoding="utf-8") as pf:
        manifest = json.load(pf)

    judul_utama = meta.get("judul_utama", "MANG KECON STORY")
    babak_list = meta.get("babak") or [{"start": 0.0, "end": 60.0, "title": "CERITA UTAMA"}]

    total_sec = srt_entries[-1]["end"] + 0.6
    total_frames = int(math.ceil(total_sec * fps))
    meta_max_end = max([b.get("end", 60.0) for b in babak_list]) or 60.0
    time_scale = total_sec / meta_max_end if meta_max_end > 0 else 1.0

    bgs = [
        Image.open(os.path.join(BG_DIR, "bg_studio_siang.png")).convert("RGBA"),
        Image.open(os.path.join(BG_DIR, "bg_studio_biru.png")).convert("RGBA"),
        Image.open(os.path.join(BG_DIR, "bg_studio_malam.png")).convert("RGBA"),
    ]
    plant = Image.open(os.path.join(PROP_DIR, "prop_tanaman_hias.png")).convert("RGBA")
    static_desk = Image.open(os.path.join(PROP_DIR, "prop_meja_dan_laptop_statis.png")).convert("RGBA")

    # Muat seluruh kelompok pose dari manifest
    char_duduk = [load_scaled(os.path.join(POSE_DIR, f), 540, 660) for f in manifest["duduk_tanpa_meja"]]
    stand_presentasi = [load_scaled(os.path.join(POSE_DIR, f), 520, 650) for f in manifest["berdiri_bicara_presentasi"]]
    stand_ekspresi = [load_scaled(os.path.join(POSE_DIR, f), 520, 650) for f in manifest["ekspresi_kaget_berpikir"]]
    walk_right = [load_scaled(os.path.join(POSE_DIR, f), 520, 650) for f in manifest["berjalan_kanan"]]
    walk_left = [load_scaled(os.path.join(POSE_DIR, f), 520, 650) for f in manifest["berjalan_kiri"]]

    all_phrases = [e["text"] for e in srt_entries]
    cached_seg_idx = -1
    cached_babak_idx = -1
    cached_pill = None
    cached_win = None
    cached_easel = None
    babak_start_frame = 1
    FLOOR_Y = 1455

    print(f"Merender {total_frames} frame ({total_sec:.1f} dtk) menggunakan 80 sprite terklasifikasi...")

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

        babak_aktif = babak_list[babak_idx]["title"]
        bg_idx = babak_idx % len(bgs)
        canvas = bgs[bg_idx].copy()

        if seg_idx != cached_seg_idx or babak_idx != cached_babak_idx:
            cached_seg_idx = seg_idx
            win_start = min(max(0, len(all_phrases) - 3), (seg_idx // 3) * 3)
            poin_slice = all_phrases[win_start : win_start + 3]
            cached_pill = make_dynamic_pill(babak_aktif)
            cached_win = make_dynamic_window_card(judul_utama, babak_aktif, poin_slice, seg_idx - win_start)
            cached_easel = make_dynamic_easel(babak_aktif, all_phrases[seg_idx])

        canvas.alpha_composite(cached_pill, ((1080 - cached_pill.width) // 2, 140))
        canvas.alpha_composite(cached_win, ((1080 - cached_win.width) // 2, 245))

        frames_in_babak = frame - babak_start_frame
        is_problem_scene = any(k in babak_aktif.lower() for k in ["masalah", "konflik", "tantangan", "kaget"])

        if babak_idx % 2 == 0:
            # --- MODE DUDUK: Karakter bergerak bebas di belakang Meja & Laptop statis ---
            canvas.alpha_composite(plant, (20, 1020))
            canvas.alpha_composite(plant, (820, 1020))

            if active_seg:
                c_idx = (frame // 9) % len(char_duduk)
                bob = -4 if (frame // 9) % 2 == 0 else 0
            else:
                c_idx = 2
                bob = 0
            c_img = char_duduk[c_idx]
            canvas.alpha_composite(c_img, (210, FLOOR_Y - c_img.height + 25 + bob))

            dx = (1080 - static_desk.width) // 2
            dy = FLOOR_Y - static_desk.height + 10
            canvas.alpha_composite(static_desk, (dx, dy))
        else:
            # --- MODE BERJALAN SAMPING -> BERDIRI PRESENTASI / EKSPRESI KAGET ---
            canvas.alpha_composite(plant, (30, 1020))
            canvas.alpha_composite(cached_easel, (570, FLOOR_Y - 515))

            if frames_in_babak < 45 and walk_right:
                prog = frames_in_babak / 45.0
                wx = int(40 + prog * 190)
                wf = walk_right[(frames_in_babak // 4) % len(walk_right)]
                canvas.alpha_composite(wf, (wx, FLOOR_Y - wf.height + 35))
            else:
                active_pool = stand_ekspresi if (is_problem_scene and stand_ekspresi) else stand_presentasi
                if active_seg:
                    s_idx = (frame // 10) % len(active_pool)
                    bob = -4 if (frame // 10) % 2 == 0 else 0
                else:
                    s_idx = 0
                    bob = 0
                sf = active_pool[s_idx]
                canvas.alpha_composite(sf, (230, FLOOR_Y - sf.height + 35 + bob))

        if active_seg:
            dur = max(0.1, active_seg["end"] - active_seg["start"])
            prog = min(1.0, max(0.0, (t - active_seg["start"]) / dur))
            sub_img = make_karaoke_subtitle(active_seg["text"], prog)
        else:
            sub_img = make_karaoke_subtitle(all_phrases[seg_idx], 1.0)
        canvas.alpha_composite(sub_img, ((1080 - sub_img.width) // 2, 1485))

        out_path = os.path.join(TEMP_DIR, f"frame_{frame:04d}.jpg")
        canvas.convert("RGB").save(out_path, quality=92)

    print("Selesai! Seluruh skrip utama telah disinkronkan permanen dengan 80 sprite bersih.")

if __name__ == "__main__":
    main()
