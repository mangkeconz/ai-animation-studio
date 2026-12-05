# AI Provider Guide

## Tujuan

Mendukung provider yang dapat diganti tanpa mengubah domain logic aplikasi.

## Kategori provider

- Text: penulisan cerita, dialog, dan storyboard.
- Image: konsep karakter, environment, dan gambar storyboard.
- Voice/TTS: narasi dan dialog.
- Video (opsional): klip video generatif.

## Kontrak adapter konseptual

Setiap adapter perlu mendefinisikan:
- identitas dan metadata provider;
- kemampuan yang didukung;
- validasi konfigurasi;
- metode generate;
- normalisasi hasil;
- penanganan error, timeout, dan pembatalan;
- informasi penggunaan/biaya jika tersedia.

## Keamanan

- Jangan pernah mengekspos API key ke browser.
- Jangan commit `.env`.
- Sediakan `.env.example` tanpa secret.
- Validasi input dan batas ukuran file.
- Redaksi secret dari log.
- Berikan opsi import manual bila tidak ada API.

## Kebijakan

Jangan menganggap semua provider gratis atau tanpa batas. Periksa harga, kuota, lisensi output, retensi data, dan ketentuan komersial sebelum integrasi.
