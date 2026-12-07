import os
import json
from PIL import Image

ELEM_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\assets\elements"
REPORT_PATH = os.path.join(ELEM_DIR, "audit_elements_report.json")

report = {"root_files": [], "subfolders": {}}

print("=== AUDIT MENYELURUH: assets\\elements ===\n")

for root, dirs, files in os.walk(ELEM_DIR):
    rel_dir = os.path.relpath(root, ELEM_DIR)
    img_files = sorted([f for f in files if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))])
    if not img_files:
        continue

    label_dir = "ROOT (assets\\elements)" if rel_dir == "." else rel_dir
    print(f"[{label_dir}] -> {len(img_files)} file:")
    items = []

    for fname in img_files:
        fpath = os.path.join(root, fname)
        im = Image.open(fpath).convert("RGBA")
        w, h = im.size
        px = im.load()
        corners = [px[0, 0], px[w-1, 0], px[0, h-1], px[w-1, h-1]]
        is_transparent = any(c[3] < 50 for c in corners)
        status_alpha = "Transparan" if is_transparent else "Solid/Opaque"

        items.append({
            "file": fname,
            "size": f"{w}x{h}",
            "alpha": status_alpha
        })
        print(f"  - {fname:<40} | {w}x{h:<9} | {status_alpha}")

    print("")
    if rel_dir == ".":
        report["root_files"] = items
    else:
        report["subfolders"][rel_dir] = items

with open(REPORT_PATH, "w", encoding="utf-8") as rf:
    json.dump(report, rf, indent=2)

print(f"[OK] Laporan lengkap tersimpan di: {REPORT_PATH}")
