# ATURAN BAKU & STANDAR LAYOUT VIDEO ANIMASI "MANG KECON"

Setiap kali membuat, mengubah, atau merender video baru di proyek ini (`remotion-studio` maupun `scripts`), WAJIB mempertahankan settingan tata letak studio dan 5 aturan animasi berikut tanpa pengecualian:

## A. Standar Tata Letak Studio Luas & Lantai Seragam (WAJIB DIPERTAHANKAN)
- **Kanvas & Kamera:** Resolusi vertikal `1080x1920` (30fps) dengan framing kamera luas (*wide studio view*) stabil (`scale = 1`, `translate = 0`).
- **Lantai Papan Kayu Seragam Full:** Menggunakan satu layer lantai papan kayu diagonal (`top: 840`, `repeating-linear-gradient(22deg, #DFBE92 0px, #DFBE92 31px, #B98A56 31px, #B98A56 35px)`) dengan `office_room_empty.png` dipotong menggunakan `clipPath: "polygon(0% 0%, 100% 0%, 100% 58%, 49% 46%, 0% 65%)"` agar warna lantai sama rata di seluruh ruangan.
- **Koordinat Objek Mati Statis (DILARANG DIUBAH/DIGESER):**
  - Kaca jendela kiri bersih tanpa objek menempel.
  - `tanaman_monstera.png`: `top: 965, left: 24, width: 175`
  - `lukisan_dinding.png`: `top: 625, left: 535, width: 92`
  - `tanaman_pohon_pojok.png`: `top: 750, left: 540, width: 195`
  - `rak_buku.png`: `top: 745, left: 825, width: 225`
  - `kursi_kantor.png`: `bottom: 545, left: 725, width: 185`
  - `meja_kerja.png`: `bottom: 460, left: 535, width: 415`
  - `tempat_pensil.png`: `bottom: 670, left: 605, width: 58`
  - `laptop.png`: `bottom: 660, left: 675, width: 155`
  - `mug.png`: `bottom: 630, left: 835, width: 58`
- **Proporsi Karakter Mang Kecon:** Tinggi terkunci `CHAR_HEIGHT = 485`, berpijak di lantai kiri-depan (`bottom: 445`, `charCenterX: 315`).

## B. 5 Aturan Mutlak Animasi Karakter
1. **Gerakan Karakter Tidak Boleh Sama:** Variasikan pose antar topik dan antar segmen narasi; dilarang mengulang siklus gerakan yang persis sama.
2. **Objek Mati Tidak Boleh Bergerak dan Berpindah:** Seluruh furnitur, dinding, jendela, tanaman, dan lantai 100% statis sepanjang video.
3. **Yang Boleh Melakukan Gerakan Hanya Karakter Utama "Mang Kecon":** Hanya Mang Kecon (beserta bayangan lantainya) yang boleh bergerak di dalam studio.
4. **Gerakan Karakter Tidak Boleh Terlalu Cepat:** Berjalan santai minimal `75 frame` (2,5 detik) dengan `Easing.inOut(Easing.ease)` dan perubahan pose minimal bertahan satu kalimat penuh.
5. **Gerakan Bibir / Mulut Karakter Harus Mengikuti Voice-Over:** Lapisan mulut berbicara (`expressions_001..004, 006`) sinkron dengan segmen aktif `audio/narasi.srt` dan menutup tersenyum (`expressions_001`) saat jeda, serta menutup video dengan lambaian tangan (`poses_action_sit_005`) di 5 detik terakhir.