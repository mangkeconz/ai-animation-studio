# GitHub Copilot Agent Prompt — Tahap 1

Kita akan memulai pembangunan AI Animation Studio.

## Keputusan proyek

1. Nama: AI Animation Studio.
2. Gaya visual: 3D Voxel / Pixel Art.
3. Metode produksi: Hybrid (AI Generator + Manual Editor).
4. Target OS: Windows.
5. Development environment: VS Code + GitHub Copilot.
6. Target output: MP4 vertikal 1080 × 1920, 30 FPS.
7. Aplikasi berjalan secara lokal.

## Tujuan

Membangun studio produksi animasi voxel yang memungkinkan pengguna membuat video dengan cerita sendiri, menggunakan karakter 3D, environment, AI-generated assets, narasi, musik, subtitle, dan animasi.

## Prinsip arsitektur

- Local-first: project dan aset dapat disimpan lokal.
- Modular: setiap engine terpisah.
- AI provider independent: tidak terkunci pada satu penyedia AI.
- Asset reusable: karakter, environment, animasi, suara, dan elemen UI dapat digunakan ulang.
- Editable: hasil AI dapat diatur dan diganti secara manual.
- Secure: API key tidak ditulis di frontend atau source code.
- Reproducible: project dapat dibuka kembali dengan konfigurasi dan aset yang sama.

## Tugas Tahap 1

1. Periksa kondisi folder/repository dan pastikan tidak menimpa proyek yang sudah ada.
2. Susun `docs/PROJECT_PLAN.md`.
3. Susun `docs/ARCHITECTURE.md`.
4. Susun `docs/ASSET_GUIDE.md`.
5. Susun `docs/AI_PROVIDER_GUIDE.md`.
6. Susun `docs/DEVELOPMENT_LOG.md`.
7. Rancang struktur folder.
8. Rancang kontrak data TypeScript untuk Project, Character, Environment, Scene, Timeline, Animation, Audio, Asset, dan AIProvider.
9. Buat diagram alur data dari cerita sampai video MP4.
10. Buat daftar dependency beserta alasan penggunaannya.
11. Evaluasi kompatibilitas library dan lisensinya.

## Teknologi yang direncanakan

- React
- TypeScript
- Vite
- Three.js
- React Three Fiber
- Drei
- Remotion
- Blender untuk pembuatan aset 3D
- FFmpeg
- Vitest

## Batasan Tahap 1

- Jangan menginstal dependency.
- Jangan mulai implementasi fitur.
- Jangan menghapus file.
- Jangan melakukan perubahan konfigurasi sistem.
- Jangan menimpa file yang sudah ada.
- Jika folder berisi file, inventarisasi dan laporkan sebelum mengubah apa pun.

## Hasil yang diharapkan

- Laporan kondisi proyek.
- Rancangan arsitektur.
- Diagram sistem.
- Rancangan struktur folder.
- Daftar dependency.
- Analisis risiko dan lisensi.
- Rencana implementasi bertahap.

Setelah dokumen selesai, BERHENTI dan tunggu persetujuan pengguna sebelum Tahap 2.
