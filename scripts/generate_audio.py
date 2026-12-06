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
current_babak = "PEMBUKA"

for line in raw_lines:
    s = line.strip()
    if not s:
        continue
    # Deteksi Judul Utama (# JUDUL) -> tidak dibaca suara, dipakai untuk header
    if s.startswith("#"):
        judul_utama = re.sub(r'^#+\s*', '', s).strip()
        continue
    # Deteksi Penanda Babak (**[0–8 detik] — PEMBUKA**) -> tidak dibaca suara, dipakai untuk UI Card
    m_babak = re.match(r'^\*+\s*\[.*?\]\s*[—\-–:]+\s*(.+?)\*+$', s)
    if m_babak:
        current_babak = m_babak.group(1).strip()
        babak_list.append(current_babak)
        continue
    # Bersihkan sisa format markdown (** atau *) agar tidak terbaca sebagai kata "bintang"
    clean_line = re.sub(r'\*+', '', s).strip()
    if clean_line:
        narasi_bersih.append(clean_line)

teks_final = "\n".join(narasi_bersih)

# Simpan metadata struktur babak untuk dipakai kartu UI visual
meta_path = os.path.join(AUDIO_DIR, "struktur_babak.json")
with open(meta_path, "w", encoding="utf-8") as mf:
    json.dump({
        "judul_utama": judul_utama,
        "babak": babak_list if babak_list else ["PEMBUKA", "INTI CERITA", "PENUTUP"],
        "kalimat": narasi_bersih
    }, mf, ensure_ascii=False, indent=2)

out_mp3 = os.path.join(AUDIO_DIR, "narasi.mp3")
out_srt = os.path.join(AUDIO_DIR, "narasi.srt")
for old_f in [out_mp3, out_srt]:
    if os.path.exists(old_f):
        os.remove(old_f)

print(f"[OK] Membaca narasi dari: {source_path}")
print(f"[OK] Judul: {judul_utama} | Total Babak: {len(babak_list)} | Total Kalimat Narasi: {len(narasi_bersih)}")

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
print("[OK] narasi.mp3 dan narasi.srt baru berhasil dibuat tanpa membacakan tag waktu/markdown!")
