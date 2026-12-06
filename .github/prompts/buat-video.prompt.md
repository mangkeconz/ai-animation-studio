---
description: Membuat video animasi storytelling Mang Kecon dari narasi.txt hingga menjadi file MP4
mode: agent
---
Jalankan alur kerja otomatis pembuatan video animasi Mang Kecon berdasarkan isi file `narasi.txt`:

1. Jika user menuliskan naskah cerita baru di dalam pesan chat ini, simpan teks tersebut ke dalam file `narasi.txt` dengan encoding UTF-8 terlebih dahulu. Jika tidak ada teks baru di chat, langsung gunakan isi `narasi.txt` yang sudah ada.
2. Jalankan perintah PowerShell `.\render_cerita.ps1` di terminal agar `scripts\generate_audio.py` membaca `narasi.txt`, menghasilkan `audio\narasi.srt` & `audio\narasi.mp3` baru, merakit frame visual, dan merender output MP4 ke folder `render\`.
3. Setelah selesai, laporkan nama file video MP4 terbaru yang berhasil dibuat di folder `render\`.
