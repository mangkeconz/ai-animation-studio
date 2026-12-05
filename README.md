# AI Animation Studio — Starter Pack

Tujuan: menyiapkan fondasi proyek AI Animation Studio dengan gaya 3D Voxel / Pixel Art dan metode produksi Hybrid (AI Generator + Manual Editor).

## Lokasi proyek Windows

`C:\Users\Lenovo\Projects\ai-animation-studio`

> Paket ini berisi dokumen rancangan dan prompt untuk GitHub Copilot. Ini belum merupakan aplikasi yang sudah berjalan dan belum memasang dependency.

## Cara memasang

1. Ekstrak seluruh isi ZIP ke:
   `C:\Users\Lenovo\Projects\ai-animation-studio`
2. Buka PowerShell:
   ```powershell
   cd "$HOME\Projects\ai-animation-studio"
   code .
   ```
3. Buka GitHub Copilot Chat, pilih mode Agent.
4. Salin prompt dari `prompts/PHASE-1-PLANNING.md`.
5. Minta Copilot mengerjakan Tahap 1 dan berhenti setelah dokumen selesai.
6. Periksa hasilnya sebelum menyetujui instalasi dependency atau implementasi.

## Keputusan proyek

- Gaya visual: 3D Voxel / Pixel Art.
- Produksi: Hybrid — AI membantu ide, naskah, storyboard, konsep aset, dan suara; editor manual tetap mengendalikan hasil.
- Target video: vertikal 9:16, 1080 × 1920, 30 FPS, MP4 H.264.
- Prinsip: local-first, modular, reusable assets, provider-independent, secure API key handling, reproducible projects.

## Catatan

- Model 2D yang dihasilkan AI tidak otomatis menjadi model 3D rigged. Pembuatan/konversi model 3D dan rigging merupakan proses tersendiri.
- Periksa lisensi dan ketentuan penggunaan Remotion serta provider AI sebelum distribusi atau penggunaan komersial.
