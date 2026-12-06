# Asset Guide

## Kategori aset

- `characters/`: model karakter voxel.
- `environments/`: ruangan dan lokasi.
- `props/`: benda dan perlengkapan.
- `animations/`: klip animasi dan data gerak.
- `backgrounds/`: gambar latar.
- `textures/`: tekstur dan material.
- `ui-elements/`: panel, dashboard, notifikasi, dan overlay.
- `audio/`: narasi, musik, dan ambience.
- `sound-effects/`: efek suara.
- `fonts/`: font yang lisensinya sesuai.

## Format yang direncanakan

- Sumber editable Blender: `.blend`.
- Preview/delivery 3D: `.glb` (glTF binary); GLB bukan pengganti sumber `.blend`.
- Gambar: PNG/JPEG/WebP.
- Audio: WAV/MP3.
- Video: MP4.
- Metadata: JSON.

## Metadata minimum

Setiap aset idealnya memiliki ID, nama, kategori, format, lokasi file, sumber, lisensi, tanggal impor, dan catatan penggunaan.

## Catatan karakter

Gambar konsep AI bukan pengganti model 3D. Untuk animasi karakter diperlukan model 3D, rig/skeleton yang sesuai, dan klip animasi atau sistem prosedural.

Aturan versi, approval, dan export ada di [ASSET-PIPELINE-HYBRID.md](ASSET-PIPELINE-HYBRID.md). Aset Mang Kecon yang ada masih berupa lembar referensi draft; belum ada `.blend`, rig, atau GLB produksi.
