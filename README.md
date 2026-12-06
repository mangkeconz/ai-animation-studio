# AI Animation Studio

Studio animasi 3D voxel/pixel-art local-first dengan karakter utama Mang Kecon.

> **Status:** dokumentasi dan aset desain saja. Aplikasi belum diimplementasikan; belum ada source code aplikasi, package manifest, atau dependency proyek.

## Arsitektur yang disetujui

- Frontend: React + TypeScript + Vite.
- Viewport 3D: Three.js melalui React Three Fiber dan Drei.
- Backend: Node.js lokal pada loopback (`127.0.0.1`).
- Penyimpanan fondasi: manifest JSON berversi dan aset di filesystem; SQLite belum diperlukan.
- Blender diakses oleh backend melalui executable yang dikonfigurasi eksplisit. `.blend` adalah sumber editable; `.glb` adalah preview/delivery.
- Integrasi AI provider, Remotion, dan FFmpeg ditunda.

Detail kanonis: [arsitektur hybrid](docs/ARCHITECTURE-HYBRID.md), [kontrak data](docs/DATA-CONTRACTS.md), [keamanan](docs/SECURITY-AND-SAFETY.md), dan [roadmap](docs/IMPLEMENTATION-ROADMAP.md).

## Memulai

Repo ini belum menyediakan aplikasi untuk dijalankan. Untuk memeriksa dokumentasi dan riwayat desain, lihat [Phase 1 planning prompt](prompts/PHASE-1-PLANNING.md) dan [Phase 1 review prompt](prompts/PHASE-1-REVIEW-AND-PHASE-2-PLAN.md). Prompt tersebut adalah artefak perencanaan historis, bukan spesifikasi implementasi terbaru.

## Karakter dan aset

Nama karakter **Mang Kecon** sudah ditetapkan. Desain visual dan lembar referensi masih draft dan belum disetujui sebagai model produksi. Ikuti [keputusan identitas](docs/CHARACTER_IDENTITY_DECISION.md), [character bible](docs/CHARACTER_BIBLE.md), dan [asset pipeline](docs/ASSET-PIPELINE-HYBRID.md).

Target keluaran produk jangka panjang adalah video vertikal 9:16, 1080 × 1920, 30 FPS, MP4 H.264. Renderer dan encoder belum dipilih; jangan menganggap Remotion atau FFmpeg sudah menjadi dependency.
