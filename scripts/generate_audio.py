import asyncio
import os
import re
import json
import edge_tts

with open(r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\config.json", "r", encoding="utf-8-sig") as f:
    cfg = json.load(f)

BASE_DIR = cfg["project_dir"]
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

primary_path = cfg.get("narasi_file", os.path.join(BASE_DIR, "narasi.txt"))
fallback_path = os.path.join(BASE_DIR, "naskah.txt")

if os.path.exists(primary_path) and os.path.getsize(primary_path) > 0:
    source_path = primary_path
elif os.path.exists(fallback_path) and os.path.getsize(fallback_path) > 0:
    source_path = fallback_path
else:
    raise FileNotFoundError(f"File narasi tidak ditemukan di: {primary_path}")

with open(source_path, "r", encoding="utf-8-sig") as f:
    raw_lines = f.read().splitlines()

judul_utama = "MANG KECON STORY"
babak_list = []
narasi_bersih = []

for line in raw_lines:
    s = line.strip()
    if not s:
        continue
    if s.startswith("#"):
        judul_utama = re.sub(r'^#+\s*', '', s).strip()
        continue
    # Tangkap rentang waktu & judul babak, misal: **[0–8 detik] — PEMBUKA**
    m_babak = re.match(r'^\*+\s*\[(\d+)\s*[–\-]\s*(\d+)\s*detik\]\s*[—\-–:]+\s*(.+?)\*+$', s, re.IGNORECASE)
    if m_babak:
        babak_list.append({
            "start": float(m_babak.group(1)),
            "end": float(m_babak.group(2)),
            "title": m_babak.group(3).strip()
        })
        continue
    # Tangkap penanda babak tanpa angka detik jika ada
    m_babak_simple = re.match(r'^\*+\s*\[.*?\]\s*[—\-–:]+\s*(.+?)\*+$', s)
    if m_babak_simple:
        prev_end = babak_list[-1]["end"] if babak_list else 0.0
        babak_list.append({
            "start": prev_end,
            "end": prev_end + 10.0,
            "title": m_babak_simple.group(1).strip()
        })
        continue

    clean_line = re.sub(r'\*+', '', s).strip()
    if clean_line:
        narasi_bersih.append(clean_line)

teks_final = "\n".join(narasi_bersih)

meta_path = os.path.join(AUDIO_DIR, "struktur_babak.json")
with open(meta_path, "w", encoding="utf-8") as mf:
    json.dump({
        "judul_utama": judul_utama,
        "babak": babak_list if babak_list else [{"start": 0.0, "end": 999.0, "title": "CERITA UTAMA"}],
        "kalimat": narasi_bersih
    }, mf, ensure_ascii=False, indent=2)

out_mp3 = os.path.join(AUDIO_DIR, "narasi.mp3")
out_srt = os.path.join(AUDIO_DIR, "narasi.srt")
for old_f in [out_mp3, out_srt]:
    if os.path.exists(old_f):
        os.remove(old_f)

async def generate():
    communicate = edge_tts.Communicate(teks_final, cfg.get("voice", "id-ID-ArdiNeural"))
    submaker = edge_tts.SubMaker()
    with open(out_mp3, "wb") as file:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                file.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)

    with open(out_srt, "w", encoding="utf-8") as srt_file:
        srt_file.write(submaker.get_srt())

asyncio.run(generate())
print(f"[OK] Audio & SRT berhasil dibuat dari {source_path} ({len(babak_list)} babak terdeteksi).")
