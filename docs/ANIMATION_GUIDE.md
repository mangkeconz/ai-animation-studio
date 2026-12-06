# Animation Guide

## Prinsip
Gerak sederhana, jelas, dan mudah dibaca. Pertahankan volume voxel dan bentuk karakter sepanjang animasi.

## Set pose dasar
1. Idle / berdiri netral.
2. Walk cycle.
3. Run cycle.
4. Wave / menyapa.
5. Point / menunjuk objek.
6. Think / berpikir.
7. Explain / menjelaskan.
8. Celebrate / merayakan.
9. Sit and type / duduk mengetik.
10. Turn / menoleh.

## Ekspresi dasar
Netral, senang, tertawa, berpikir, terkejut, sedih, marah ringan, berkedip.

## Panduan timing awal
- Idle: loop lembut, gerakan kecil.
- Gesture: antisipasi singkat, aksi jelas, lalu settle.
- Walk: gunakan loop simetris dan uji kontak kaki.
- Dialog: sinkronkan gerak kepala/tangan dengan penekanan kalimat.
- Hindari gerakan tangan yang menembus laptop/meja atau tubuh.

## QA setiap klip
- Periksa clipping dan penetrasi mesh.
- Periksa foot sliding.
- Periksa perubahan bentuk rambut/wajah.
- Periksa framing pada rasio 9:16.
- Periksa bahwa pose awal dan akhir cocok bila klip dibuat loop.
