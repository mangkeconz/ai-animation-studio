import os
import glob
import json
from PIL import Image

BASE_DIR = r"C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
POSE_DIR = os.path.join(BASE_DIR, "assets", "elements", "character_poses")
MANIFEST_PATH = os.path.join(POSE_DIR, "poses_manifest.json")

# Pemetaan akurat berdasarkan isi visual tiap seri sprite Mang Kecon
manifest = {
    "duduk_tanpa_meja": [
        "char_duduk_01_bicara.png",
        "char_duduk_02_ketik.png",
        "char_duduk_03_senyum.png",
        "char_duduk_04_jelaskan.png",
    ],
    "berdiri_bicara_presentasi": [
        "pose_05_berdiri_sapa.png",
        "pose_07_berdiri_tunjuk.png",
        "pose_08_berdiri_senang.png",
        "pose_09_berdiri_antusias.png",
        "pose_10_berdiri_netral.png",
        "pose_11_berdiri_bicara.png",
        "mang_kecon_06_poses_desk_action_05.png",
        "mang_kecon_06_poses_desk_action_06.png",
        "mang_kecon_06_poses_desk_action_07.png",
        "mang_kecon_06_poses_desk_action_08.png",
        "mang_kecon_06_poses_desk_action_09.png",
    ],
    "ekspresi_kaget_berpikir": [
        "pose_12_berdiri_kaget.png",
        "mang_kecon_05_expressions_turn_01.png",
        "mang_kecon_05_expressions_turn_02.png",
        "mang_kecon_05_expressions_turn_03.png",
        "mang_kecon_05_expressions_turn_04.png",
        "mang_kecon_05_expressions_turn_05.png",
    ],
    "berjalan_kanan": [f"mang_kecon_02_side_right_walk_{i:02d}.png" for i in range(1, 12)],
    "berjalan_kiri": [f"mang_kecon_03_side_left_walk_{i:02d}.png" for i in range(1, 12)],
    "berjalan_depan": [f"mang_kecon_01_front_walk_{i:02d}.png" for i in range(1, 12)],
    "menghadap_belakang_idle": [f"mang_kecon_04_back_and_idle_{i:02d}.png" for i in range(1, 12)],
}

# Filter hanya file yang benar-benar ada di folder
for k in manifest:
    manifest[k] = [f for f in manifest[k] if os.path.exists(os.path.join(POSE_DIR, f))]

with open(MANIFEST_PATH, "w", encoding="utf-8") as mf:
    json.dump(manifest, mf, indent=2)

print("[OK] Pemetaan kategori akurat selesai disimpan ke poses_manifest.json:")
for k, v in manifest.items():
    print(f"  - {k:<26}: {len(v)} sprite")
