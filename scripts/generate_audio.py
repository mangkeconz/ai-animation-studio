import os
import re
import json
import asyncio
import subprocess
import edge_tts
import imageio_ffmpeg

BASE_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
NARASI_PATH = os.path.join(BASE_DIR, "narasi.txt")
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
MP3_PATH = os.path.join(AUDIO_DIR, "narasi.mp3")
SRT_PATH = os.path.join(AUDIO_DIR, "narasi.srt")
META_PATH = os.path.join(AUDIO_DIR, "struktur_babak.json")
os.makedirs(AUDIO_DIR, exist_ok=True)

VOICE = "id-ID-ArdiNeural"

def parse_narasi(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        lines = f.read().splitlines()

    judul_utama = "PERKENALAN MANG KECON"
    babak_list = []
    spoken_lines = []
    curr_babak = None

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            judul_utama = line.lstrip("# ").strip()
            continue

        # Deteksi penanda babak: **[0–15 detik] — SALAM & PERKENALAN**
        m = re.match(r"^\*\*\[(\d+)\s*[–-]\s*(\d+)\s*detik\]\s*[—-]\s*(.+?)\*\*$", line, re.IGNORECASE)
        if m:
            if curr_babak:
                babak_list.append(curr_babak)
            curr_babak = {
                "start": float(m.group(1)),
                "end": float(m.group(2)),
                "title": m.group(3).strip()
            }
            continue

        if line.startswith("**") and line.endswith("**"):
            continue

        spoken_lines.append(line)

    if curr_babak:
        babak_list.append(curr_babak)
    if not babak_list:
        babak_list = [{"start": 0.0, "end": 60.0, "title": judul_utama}]

    return judul_utama, babak_list, spoken_lines

def format_srt_time(sec):
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_srt_from_lines(lines, total_duration):
    total_chars = sum(max(1, len(l)) for l in lines)
    curr = 0.0
    blocks = []
    for idx, line in enumerate(lines, 1):
        dur = (max(1, len(line)) / total_chars) * total_duration
        start_t = curr
        end_t = min(total_duration, curr + dur)
        blocks.append(f"{idx}\n{format_srt_time(start_t)} --> {format_srt_time(end_t)}\n{line}")
        curr = end_t
    with open(SRT_PATH, "w", encoding="utf-8") as sf:
        sf.write("\n\n".join(blocks) + "\n")

def get_audio_duration(filepath):
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    res = subprocess.run([ffmpeg_exe, "-i", filepath], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res.stderr)
    if m:
        return int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))
    return 0.0

async def try_edge_tts(full_text):
    tmp_mp3 = MP3_PATH + ".tmp"
    for attempt in range(1, 4):
        try:
            communicate = edge_tts.Communicate(full_text, VOICE)
            submaker = edge_tts.SubMaker()
            with open(tmp_mp3, "wb") as f:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                        submaker.feed(chunk)

            if os.path.exists(tmp_mp3) and os.path.getsize(tmp_mp3) > 4096:
                os.replace(tmp_mp3, MP3_PATH)
                srt_content = submaker.get_srt()
                if srt_content and srt_content.strip():
                    with open(SRT_PATH, "w", encoding="utf-8") as sf:
                        sf.write(srt_content)
                return True
        except Exception as e:
            print(f"[Percobaan {attempt}/3] Koneksi edge-tts terputus: {e}")
            await asyncio.sleep(2)
    if os.path.exists(tmp_mp3):
        os.remove(tmp_mp3)
    return False

def fallback_windows_tts(full_text):
    """Cadangan offline memakai Windows Speech Synthesizer jika internet terputus."""
    print("[INFO] Menggunakan cadangan suara offline Windows TTS...")
    wav_tmp = os.path.join(AUDIO_DIR, "narasi_offline.wav")
    txt_tmp = os.path.join(AUDIO_DIR, "narasi_clean.txt")
    with open(txt_tmp, "w", encoding="utf-8") as tf:
        tf.write(full_text)

    ps_cmd = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.Rate = 0; "
        f"$s.SetOutputToWaveFile('{wav_tmp}'); "
        f"$txt = Get-Content -Path '{txt_tmp}' -Raw -Encoding UTF8; "
        "$s.Speak($txt); $s.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ffmpeg_exe, "-y", "-i", wav_tmp, "-codec:a", "libmp3lame", "-qscale:a", "2", MP3_PATH], check=True)
    if os.path.exists(wav_tmp):
        os.remove(wav_tmp)
    if os.path.exists(txt_tmp):
        os.remove(txt_tmp)

async def main():
    judul_utama, babak_list, spoken_lines = parse_narasi(NARASI_PATH)
    with open(META_PATH, "w", encoding="utf-8") as mf:
        json.dump({"judul_utama": judul_utama, "babak": babak_list}, mf, indent=2, ensure_ascii=False)

    full_text = " ".join(spoken_lines)
    ok = await try_edge_tts(full_text)
    if not ok:
        fallback_windows_tts(full_text)

    dur = get_audio_duration(MP3_PATH)
    if dur <= 1.0 or not os.path.exists(MP3_PATH) or os.path.getsize(MP3_PATH) < 4096:
        raise RuntimeError("Gagal menghasilkan audio narasi.mp3 yang valid.")

    # Pastikan narasi.srt selalu berisi baris kalimat yang rapi
    if not os.path.exists(SRT_PATH) or os.path.getsize(SRT_PATH) < 20:
        write_srt_from_lines(spoken_lines, dur)

    print(f"[OK] Audio & subtitle siap ({dur:.1f} detik, {os.path.getsize(MP3_PATH)//1024} KB).")

if __name__ == "__main__":
    asyncio.run(main())