# Architecture — AI Animation Studio

## Arsitektur tingkat tinggi

```text
Story / Script
     |
     v
AI Orchestrator -----> Text / Image / Voice / Optional Video Providers
     |                                  |
     v                                  v
Storyboard                         Generated Assets
     |                                  |
     +---------------> Asset Manager <--+
                           |
                           v
Project + Scene Builder
          |
          v
Timeline / Animation / Audio
          |
          v
Three.js Preview + Remotion Composition
          |
          v
Render Queue / FFmpeg
          |
          v
MP4 Output
```

## Modul utama

- Project Manager: metadata, penyimpanan, versi, dan pembukaan project.
- Asset Manager: katalog, metadata, import, validasi, dan penggunaan ulang aset.
- Voxel Character Studio: model GLB/GLTF, material, rig, pose, dan animasi.
- Environment Studio: scene 3D, props, pencahayaan, dan kamera.
- AI Orchestrator: abstraksi provider dan pengelolaan permintaan AI.
- Story/Scene Builder: cerita, storyboard, durasi, dan urutan scene.
- Animation Engine: keyframe, transformasi, kamera, dan transisi.
- Audio Engine: narasi, musik, efek suara, dan subtitle timing.
- Renderer: komposisi video, preview, render, dan ekspor.

## Prinsip

- Pisahkan UI, domain logic, provider adapters, dan rendering.
- Simpan project dalam format terdokumentasi dan terversi.
- Simpan API key hanya di backend/environment yang tidak masuk Git.
- Gunakan manifest aset dengan ID stabil dan metadata lisensi/sumber.
- Sediakan fallback manual import jika provider AI tidak dikonfigurasi.
- Evaluasi kompatibilitas Remotion, React, dan lisensinya sebelum memilih versi.
