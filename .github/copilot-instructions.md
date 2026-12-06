# Instruksi Proyek: Animasi Storytelling Mang Kecon
- Lokasi Proyek: `C:\Users\Lenovo\Projects\animasi-ai-mang-kecon`
- Konfigurasi Utama: `config.json`
- Aset Karakter & Panggung DEFAULT (Wajib Digunakan):
  - Karakter Mang Kecon: `assets\elements\character_poses` (berasal dari `assets\sprites_transparent`).
  - Latar Studio: `assets\elements\backgrounds` (`bg_studio_siang.png`, `bg_studio_biru.png`, `bg_studio_malam.png`).
  - Properti: `assets\elements\props` (`prop_tanaman_hias.png`, `prop_meja_laptop.png`, `prop_papan_presentasi.png`).
  - Kartu UI & Subtitle Karaoke: `assets\elements\ui_cards` (dihasilkan dinamis oleh `scripts\render_storyboard_frames.py`).
- Alur Pembuatan Video Otomatis:
  1. Sumber teks cerita ada di `naskah.txt`.
  2. Jalankan `.\render_cerita.ps1` untuk men-generate audio (`scripts\generate_audio.py`), merakit frame komposisi (`scripts\render_storyboard_frames.py`), dan menggabungkan menjadi 1 file MP4 tunggal di `render\`.
- Jika user memberi perintah "buat video" atau `/buat-video`, simpan cerita ke `naskah.txt` (jika diberikan di chat) lalu jalankan `.\render_cerita.ps1`.
