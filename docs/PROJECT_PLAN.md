# Project Plan — AI Animation Studio

This is the high-level product plan. The approved technical baseline and implementation gates are maintained in [ARCHITECTURE-HYBRID.md](ARCHITECTURE-HYBRID.md) and [IMPLEMENTATION-ROADMAP.md](IMPLEMENTATION-ROADMAP.md).

## Visi

Aplikasi lokal untuk merancang, menyusun, dan merender video animasi edukasi/cerita dengan visual 3D voxel.

## Keputusan awal

- Visual: 3D Voxel / Pixel Art.
- Produksi: Hybrid (AI-assisted + manual editing).
- Target output: 9:16, 1080 × 1920, 30 FPS, MP4 H.264.
- Target platform pengembangan: Windows + VS Code.
- Frontend: React + TypeScript + Vite; viewport 3D: Three.js melalui React Three Fiber dan Drei.
- Backend: Node.js lokal pada loopback.
- Penyimpanan awal: manifest JSON berversi dan aset di filesystem; SQLite belum diperlukan.
- `.blend` adalah sumber editable; `.glb` adalah format preview/delivery.
- Blender dijalankan lewat backend hanya dari executable yang dikonfigurasi eksplisit.
- Integrasi AI, Remotion, dan FFmpeg ditunda.

## Milestone

1. Audit dan arsitektur — selesai.
2. Finalisasi dokumentasi Phase 2A — selesai.
3. Fondasi aplikasi — belum dimulai; menunggu persetujuan implementasi dan keputusan versi dependency.
4. Project Manager dan Asset Manager.
5. Viewport dan Mang Kecon Character Studio.
6. Otomasi Blender dan export aset.
7. Environment, scene, timeline, dan audio.
8. Integrasi AI opsional.
9. Render video dan encoding setelah evaluasi lisensi/kompatibilitas.
10. QA, dokumentasi, backup, dan kesiapan distribusi.

## Milestone pertama

Dashboard lokal berjalan; project dapat dibuka dan aset GLB dapat dipratinjau. Model, rig, dan video demo bukan bagian dari fondasi sampai pipeline aset dan rendering mendapat persetujuan tersendiri.

## Aturan

Setiap milestone memiliki checkpoint, pengujian, catatan perubahan, dan persetujuan sebelum tahap berisiko berikutnya.
