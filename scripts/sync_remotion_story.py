import os
import re
import json
import math
import subprocess
import imageio_ffmpeg

BASE_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
SRT_PATH = os.path.join(BASE_DIR, "audio", "narasi.srt")
META_PATH = os.path.join(BASE_DIR, "audio", "struktur_babak.json")
MP3_PATH = os.path.join(BASE_DIR, "audio", "narasi.mp3")
OUT_JSON = os.path.join(BASE_DIR, "remotion-studio", "src", "storyData.json")

def srt_to_sec(s):
    h, m, rest = s.strip().split(":")
    sec, ms = rest.split(",")
    return int(h)*3600 + int(m)*60 + int(sec) + int(ms)/1000.0

def get_mp3_dur(path):
    if not os.path.exists(path) or os.path.getsize(path) < 4096:
        return 0.0
    res = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res.stderr)
    return (int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))) if m else 0.0

cues = []
if os.path.exists(SRT_PATH):
    with open(SRT_PATH, "r", encoding="utf-8-sig") as f:
        blocks = re.split(r"\n\s*\n", f.read().strip())
    for b in blocks:
        lines = b.strip().splitlines()
        if len(lines) >= 3:
            m = re.match(r"(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})", lines[1])
            if m:
                cues.append({
                    "start": srt_to_sec(m.group(1)),
                    "end": srt_to_sec(m.group(2)),
                    "text": " ".join(lines[2:]).strip()
                })

meta = {"judul_utama": "PERKENALAN MANG KECON", "babak": [{"start": 0, "end": 60, "title": "CERITA UTAMA"}]}
if os.path.exists(META_PATH):
    with open(META_PATH, "r", encoding="utf-8-sig") as mf:
        meta = json.load(mf)

mp3_dur = get_mp3_dur(MP3_PATH)
has_valid_audio = mp3_dur > 1.0
srt_dur = (cues[-1]["end"] + 0.8) if cues else 60.0
total_sec = max(mp3_dur + 0.5, srt_dur) if has_valid_audio else srt_dur

data = {
    "judulUtama": meta.get("judul_utama", "PERKENALAN MANG KECON"),
    "durationInFrames": int(math.ceil(total_sec * 30)),
    "hasAudio": has_valid_audio,
    "babakList": meta.get("babak") or [{"start": 0, "end": total_sec, "title": "CERITA UTAMA"}],
    "cues": cues
}

with open(OUT_JSON, "w", encoding="utf-8") as out:
    json.dump(data, out, indent=2, ensure_ascii=False)

print(f"[OK] Sinkronisasi Remotion selesai ({len(cues)} baris subtitle, total {total_sec:.1f} detik, audio={has_valid_audio}).")