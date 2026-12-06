import os
import glob
import json
from PIL import Image

BASE_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
POSE_DIR = os.path.join(BASE_DIR, "assets", "elements", "character_poses")
MANIFEST_PATH = os.path.join(POSE_DIR, "poses_manifest.json")

files = sorted(glob.glob(os.path.join(POSE_DIR, "*.png")))
print(f"=== DITEMUKAN {len(files)} FILE SPRITE DI character_poses ===\n")

manifest = {"duduk": [], "berdiri": [], "berjalan": [], "lainnya": []}

for fpath in files:
    fname = os.path.basename(fpath)
    im = Image.open(fpath).convert("RGBA")
    w, h = im.size
    px = im.load()

    # Cek apakah masih memiliki background solid di sudut gambar (putih/abu/hijau polos)
    corners = [px[0, 0], px[w-1, 0], px[0, h-1], px[w-1, h-1]]
    has_solid_bg = any(c[3] > 200 for c in corners)

    # Jika sudut gambar masih solid (belum transparan), hapus background luar via flood-fill
    if has_solid_bg:
        bg_r, bg_g, bg_b, _ = corners[0]
        visited = set()
        queue = [(0, 0), (w-1, 0), (0, h-1), (w-1, h-1)]
        for q in queue:
            visited.add(q)
        while queue:
            cx, cy = queue.pop(0)
            r, g, b, a = px[cx, cy]
            if a > 0 and abs(r - bg_r) <= 28 and abs(g - bg_g) <= 28 and abs(b - bg_b) <= 28:
                px[cx, cy] = (0, 0, 0, 0)
                for nx, ny in ((cx+1, cy), (cx-1, cy), (cx, cy+1), (cx, cy-1)):
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append((nx, ny))
        im.save(fpath)

    # Kelompokkan otomatis berdasarkan kata kunci nama file
    low = fname.lower()
    if any(k in low for k in ["duduk", "sit", "desk", "ketik"]):
        kategori = "duduk"
    elif any(k in low for k in ["jalan", "walk", "run", "lari"]):
        kategori = "berjalan"
    elif any(k in low for k in ["berdiri", "stand", "sapa", "tunjuk", "bicara", "kaget", "senang", "antusias", "netral"]):
        kategori = "berdiri"
    else:
        kategori = "lainnya"

    manifest[kategori].append(fname)
    status_bg = "Dibersihkan ke Transparan" if has_solid_bg else "Sudah Transparan"
    print(f"- {fname:<35} | {w}x{h} | Kategori: {kategori:<8} | {status_bg}")

with open(MANIFEST_PATH, "w", encoding="utf-8") as mf:
    json.dump(manifest, mf, indent=2)

print(f"\n[OK] Daftar sprite berhasil disimpan ke: {MANIFEST_PATH}")
