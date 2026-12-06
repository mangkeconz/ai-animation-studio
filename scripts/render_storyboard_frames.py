import os
import re
import json
import math
import textwrap
from PIL import Image, ImageDraw, ImageFont

with open(r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\config.json", "r", encoding="utf-8-sig") as f:
    cfg = json.load(f)

BASE_DIR = cfg["project_dir"]
TEMP_DIR = os.path.join(BASE_DIR, "render", "temp")
SRT_PATH = os.path.join(BASE_DIR, "audio", "narasi.srt")
META_PATH = os.path.join(BASE_DIR, "audio", "struktur_babak.json")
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

def clean_phrase(text, max_len=34):
    t = re.sub(r'[.,!?"]+$', '', text.strip())
    if len(t) <= max_len:
        return t
    cut = t[:max_len].rsplit(' ', 1)[0]
    return cut if len(cut) > 10 else t[:max_len]

def make_dynamic_pill(babak_title):
    pill = Image.new("RGBA", (820, 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    draw_rounded_box(d, [10, 10, 810, 74], 32, fill=(25, 30, 42, 245), outline=(255, 255, 255, 90), width=2)
    label = clean_phrase(babak_title, 38).upper()
    d.text((410, 42), label, fill=(255, 255, 255, 255), font=get_font(26, True), anchor="mm")
    return pill

def make_dynamic_window_card(judul_utama, babak_title, poin_list, active_idx):
    win = Image.new("RGBA", (920, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(win)
    draw_rounded_box(d, [18, 22, 908, 488], 28, fill=(15, 23, 42, 45))
    draw_rounded_box(d, [10, 10, 900, 476], 28, fill=(255, 255, 255, 252), outline=(210, 220, 235, 255), width=4)
    d.rectangle([14, 14, 896, 66], fill=(242, 246, 252, 255))
    for idx, col in enumerate([(255, 95, 86, 255), (255, 189, 46, 255), (39, 201, 63, 255)]):
        d.ellipse([36 + idx*28, 31, 54 + idx*28, 49], fill=col)

    # Judul utama cerita di bar atas window
    d.text((460, 40), clean_phrase(judul_utama, 44).upper(), fill=(71, 85, 105, 255), font=get_font(20, True), anchor="mm")

    # Panel kiri: Nama Babak Aktif (misal: PEMBUKA, AI MULAI MEMIMPIN, dll.)
    draw_rounded_box(d, [42, 92, 405, 440], 20, fill=(245, 249, 255, 255), outline=(220, 230, 245, 255), width=3)
    babak_lines = textwrap.wrap(babak_title.upper(), width=15)
    start_by = 195 if len(babak_lines) == 1 else 172
    for bi, bline in enumerate(babak_lines[:2]):
        d.text((223, start_by + bi * 42), bline, fill=(30, 58, 138, 255), font=get_font(30, True), anchor="mm")

    draw_rounded_box(d, [70, 325, 377, 382], 14, fill=(34, 197, 94, 255))
    d.text((223, 353), "MANG KECON", fill=(255, 255, 255, 255), font=get_font(22, True), anchor="mm")

    # Panel kanan: Poin Cerita yang sedang dibahas
    for row in range(min(3, len(poin_list))):
        y0 = 100 + row * 112
        is_curr = (row == active_idx)
        bg_c = (238, 246, 255, 255) if is_curr else (248, 250, 253, 255)
        bd_c = (59, 130, 246, 255) if is_curr else (215, 225, 240, 255)
        draw_rounded_box(d, [430, y0, 868, y0 + 92], 18, fill=bg_c, outline=bd_c, width=3)
        circle_c = (34, 197, 94, 255) if row <= active_idx else (148, 163, 184, 255)
        d.ellipse([452, y0 + 26, 492, y0 + 66], fill=circle_c)
        d.line([(463, y0 + 46), (470, y0 + 54), (482, y0 + 38)], fill=(255, 255, 255, 255), width=4)
        short_p = clean_phrase(poin_list[row], 27)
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

def main():
    fps = cfg["fps"]
    srt_entries = parse_srt(SRT_PATH)
    if not srt_entries:
        raise RuntimeError("File narasi.srt kosong atau tidak ditemukan.")

    meta = {"judul_utama": "MANG KECON STORY", "babak": ["PEMBUKA", "INTI CERITA", "PENUTUP"]}
    if os.path.exists(META_PATH):
        with open(META_PATH, "r", encoding="utf-8") as mf:
            meta = json.load(mf)

    judul_utama = meta.get("judul_utama", "MANG KECON STORY")
    babak_list = meta.get("babak") or ["PEMBUKA"]

    total_sec = srt_entries[-1]["end"] + 0.6
    total_frames = int(math.ceil(total_sec * fps))

    bgs = [
        Image.open(os.path.join(cfg["default_bg_dir"], "bg_studio_siang.png")).convert("RGBA"),
        Image.open(os.path.join(cfg["default_bg_dir"], "bg_studio_biru.png")).convert("RGBA"),
        Image.open(os.path.join(cfg["default_bg_dir"], "bg_studio_malam.png")).convert("RGBA"),
    ]
    plant = Image.open(os.path.join(cfg["default_props_dir"], "prop_tanaman_hias.png")).convert("RGBA")
    
    pose_names = [
        "pose_01_meja_bicara.png",
        "pose_03_meja_senyum.png",
        "pose_04_meja_jelaskan.png",
        "pose_02_meja_ketik.png",
    ]
    char_poses = []
    for p in pose_names:
        fp = os.path.join(cfg["default_sprite_dir"], p)
        if os.path.exists(fp):
            img = Image.open(fp).convert("RGBA")
            scale = min(880 / img.width, 680 / img.height)
            char_poses.append(img.resize((int(img.width * scale), int(img.height * scale)), Image.Resampling.NEAREST))

    all_phrases = [e["text"] for e in srt_entries]
    cached_seg_idx = -1
    cached_pill = None
    cached_win = None

    print(f"Merender {total_frames} frame ({total_sec:.1f} detik)...")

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

        # Petakan segmen SRT ke babak cerita secara proporsional
        babak_idx = min(len(babak_list) - 1, int((seg_idx / max(1, len(srt_entries))) * len(babak_list)))
        babak_aktif = babak_list[babak_idx]

        bg_idx = babak_idx % len(bgs)
        canvas = bgs[bg_idx].copy()
        canvas.alpha_composite(plant, (20, 1020))
        canvas.alpha_composite(plant, (820, 1020))

        if seg_idx != cached_seg_idx:
            cached_seg_idx = seg_idx
            group_start = (seg_idx // 3) * 3
            poin_slice = all_phrases[group_start : group_start + 3]
            cached_pill = make_dynamic_pill(babak_aktif)
            cached_win = make_dynamic_window_card(judul_utama, babak_aktif, poin_slice, seg_idx - group_start)

        canvas.alpha_composite(cached_pill, ((1080 - cached_pill.width) // 2, 140))
        canvas.alpha_composite(cached_win, ((1080 - cached_win.width) // 2, 245))

        if active_seg:
            pose_idx = (frame // 12) % len(char_poses)
            bounce_y = -4 if (frame // 12) % 2 == 0 else 0
        else:
            pose_idx = 1 if len(char_poses) > 1 else 0
            bounce_y = 0

        char_img = char_poses[pose_idx]
        canvas.alpha_composite(char_img, ((1080 - char_img.width) // 2, 1440 - char_img.height + bounce_y))

        if active_seg:
            dur = max(0.1, active_seg["end"] - active_seg["start"])
            prog = min(1.0, max(0.0, (t - active_seg["start"]) / dur))
            sub_img = make_karaoke_subtitle(active_seg["text"], prog)
        else:
            sub_img = make_karaoke_subtitle(all_phrases[seg_idx], 1.0)
        canvas.alpha_composite(sub_img, ((1080 - sub_img.width) // 2, 1485))

        out_path = os.path.join(TEMP_DIR, f"frame_{frame:04d}.jpg")
        canvas.convert("RGB").save(out_path, quality=92)

    print("Seluruh frame selesai dirender!")

if __name__ == "__main__":
    main()
