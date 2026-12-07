# CHECKPOINT PROYEK ANIMASI AI MANG KECON
- **Tanggal Checkpoint:** 2026-12-07
- **Tag Git:** `checkpoint-remotion-wide-studio-v1`

## Kondisi Terakhir yang Sudah Terkunci
1. **Pipeline Otomatis (`render_cerita.ps1`):**
   - Membaca `narasi.txt` -> `scripts/generate_audio.py` (`edge-tts` dengan auto-retry & fallback offline Windows TTS) -> `scripts/sync_remotion_story.py` -> merender MP4 melalui `remotion-studio` (`MangKeconStory`).
2. **Standar Layout & Aturan VS Code (`.github/copilot-instructions.md` & `.vscode/settings.json`):**
   - Framing *wide studio view* (`1080x1920`, 30fps) dengan lantai papan kayu diagonal seragam (`#DFBE92` + `#B98A56`) dan koordinat furnitur statis terkunci.
   - 5 aturan wajib: variasi pose anti-repetisi, objek mati 100% statis, hanya Mang Kecon yang bergerak, tempo santai, dan *lip-sync* bibir sinkron dengan `audio/narasi.srt` + lambaian tangan penutup di 5 detik terakhir.
3. **Naskah Aktif (`narasi.txt`):**
   - *"Jika 1 Hari Presiden Indonesia Digantikan AI"* (60 detik, 4 babak).

## Cara Melanjutkan di Lain Waktu
1. Aktifkan environment Python jika menjalankan skrip terpisah: `.\.venv\Scripts\Activate.ps1`
2. Jika folder Junction di `remotion-studio/public` belum ada setelah clone baru, jalankan:
   `cmd /c mklink /J "remotion-studio\public\assets" "assets"` dan `cmd /c mklink /J "remotion-studio\public\audio" "audio"`
3. Edit `narasi.txt` lalu jalankan `.\render_cerita.ps1` untuk merender video baru.