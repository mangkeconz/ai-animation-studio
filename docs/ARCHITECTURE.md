# Arsitektur — AI Animation Studio

Dokumen ini adalah ringkasan berbahasa Indonesia. **Rujukan arsitektur kanonis** adalah [ARCHITECTURE-HYBRID.md](ARCHITECTURE-HYBRID.md); jangan menggunakan diagram lama sebagai keputusan integrasi AI atau video.

## Baseline yang disetujui

- Frontend: React + TypeScript + Vite.
- Viewport 3D: Three.js melalui React Three Fiber dan Drei.
- Backend: Node.js lokal, terikat ke `127.0.0.1` secara default.
- Penyimpanan awal: manifest JSON berversi dan aset pada filesystem; SQLite tidak diperlukan untuk fondasi.
- Blender: dijalankan oleh backend melalui executable yang dikonfigurasi eksplisit dan operasi yang di-allowlist.
- `.blend` adalah sumber 3D editable; `.glb` adalah format preview/delivery.
- Integrasi AI provider, Remotion, dan FFmpeg ditunda.

## Alur utama

```text
React UI -> Node.js local API -> validasi project/job -> Blender (operasi terdaftar)
    ^                                                  |
    |                                                  v
    +--- baca metadata dan preview GLB <--- project JSON + aset filesystem
```

Dokumen ini tidak menyatakan bahwa modul atau aplikasi tersebut sudah diimplementasikan. Lihat [DATA-CONTRACTS.md](DATA-CONTRACTS.md), [SECURITY-AND-SAFETY.md](SECURITY-AND-SAFETY.md), dan [IMPLEMENTATION-ROADMAP.md](IMPLEMENTATION-ROADMAP.md) untuk detail.
