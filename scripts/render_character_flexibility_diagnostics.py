"""Bukti fleksibilitas satu kontrak rig untuk stickman dan humanoid.

Semua frame karakter dirender oleh render_scene (backend Skia). Pillow hanya
menyusun panel, crop detail, dan menambahkan label diagnostik.
"""
from __future__ import annotations

import json
import shutil
from math import hypot
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video2d.characters import (
    CharacterDefinition,
    CharacterRig,
    pose_delta_for_limb,
    resolve_body_anchors,
    solve_two_bone,
    AnchorAsset,
    AnchorDefinition,
    AnchorInteraction,
    AnchorLink,
    anchor_asset_from_rig,
    resolve_anchor,
    validate_interaction,
)
from video2d.rendering import render_scene

ROOT = Path("benchmark-output")
HUMANOID_DIR = ROOT / "character-fixture"
STICK_DIR = ROOT / "character-flex-fixture"
STICK_DIR.mkdir(parents=True, exist_ok=True)
FONT = ImageFont.load_default()


def svg(name: str, width: int, height: int, body: str) -> None:
    (STICK_DIR / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{body}</svg>',
        encoding="utf-8",
    )


def geometry(width: int, height: int, **anchors):
    return {"width": width, "height": height, "anchors": anchors}


def anchor(x: float, y: float):
    return {"x": x, "y": y}


def joint(nodes, name: str, parent: str, x: float, y: float):
    nodes.append({
        "id": name, "parent": parent, "x": x, "y": y,
        "geometry": geometry(1, 1, pusat=anchor(0, 0)),
    })


def segment(nodes, name: str, asset: str, parent: str, x: float, y: float,
            width: int, height: int, pivot, end, order: int, rotation: float = 0):
    nodes.append({
        "id": name, "parent": parent, "asset": asset, "x": x, "y": y,
        "pivot": {"x": pivot[0], "y": pivot[1]},
        "rotation_deg": rotation, "render_order": order,
        "geometry": geometry(
            width, height,
            pangkal=anchor(pivot[0], pivot[1]),
            ujung=anchor(end[0], end[1]),
        ),
    })


def buat_stickman():
    svg("kepala", 30, 30, '<circle cx="15" cy="15" r="12" fill="#20242b"/>')
    svg("batang", 8, 62, '<path d="M4 2 L4 60" stroke="#20242b" stroke-width="6" stroke-linecap="round"/>')
    svg("ruas", 8, 34, '<path d="M4 2 L4 32" stroke="#20242b" stroke-width="6" stroke-linecap="round"/>')
    svg("tangan", 12, 12, '<circle cx="6" cy="6" r="5" fill="#20242b"/>')
    svg("kaki", 26, 10, '<path d="M3 4 L23 7" stroke="#20242b" stroke-width="6" stroke-linecap="round"/>')

    nodes = [{"id": "akar", "geometry": geometry(1, 1, body_center=anchor(0, 0))}]
    segment(nodes, "torso", "batang", "akar", -4, -60, 8, 62,
            (4, 60), (4, 2), 20)
    nodes.append({
        "id": "kepala", "parent": "akar", "asset": "kepala",
        "x": -15, "y": -94, "pivot": {"x": 15, "y": 30},
        "render_order": 40, "geometry": geometry(30, 30, pusat=anchor(15, 15)),
    })

    for side, shoulder_x, shoulder_rot, hip_x, hip_rot in (
        ("kiri", 0, -28, -2, -8), ("kanan", 8, 28, 2, 8)
    ):
        shoulder = f"bahu-{side}"
        joint(nodes, shoulder, "torso", shoulder_x, 14)
        upper = f"lengan-atas-{side}"
        segment(nodes, upper, "ruas", shoulder, -4, -2, 8, 34,
                (4, 2), (4, 32), 25, shoulder_rot)
        elbow = f"siku-{side}"
        joint(nodes, elbow, upper, 4, 32)
        lower = f"lengan-bawah-{side}"
        segment(nodes, lower, "ruas", elbow, -4, -2, 8, 34,
                (4, 2), (4, 32), 26)
        wrist = f"pergelangan-{side}"
        joint(nodes, wrist, lower, 4, 32)
        nodes.append({
            "id": f"tangan-{side}", "parent": wrist, "asset": "tangan",
            "x": -6, "y": -6, "pivot": {"x": 6, "y": 6},
            "render_order": 30,
            "geometry": geometry(12, 12, palm=anchor(6, 6)),
        })

    for side, hip_x, hip_rot in (("kiri", 2, -8), ("kanan", 6, 8)):
        hip = f"pinggul-{side}"
        joint(nodes, hip, "torso", hip_x, 60)
        thigh = f"paha-{side}"
        segment(nodes, thigh, "ruas", hip, -4, -2, 8, 34,
                (4, 2), (4, 32), 5, hip_rot)
        knee = f"lutut-{side}"
        joint(nodes, knee, thigh, 4, 32)
        calf = f"betis-{side}"
        segment(nodes, calf, "ruas", knee, -4, -2, 8, 34,
                (4, 2), (4, 32), 6)
        ankle = f"pergelangan-kaki-{side}"
        joint(nodes, ankle, calf, 4, 32)
        nodes.append({
            "id": f"telapak-{side}", "parent": ankle, "asset": "kaki",
            "x": -4, "y": -4, "pivot": {"x": 4, "y": 4},
            "render_order": 8,
            "geometry": geometry(26, 10, sole=anchor(13, 8)),
        })

    poses = {
        "netral": {},
        "dekat-wajah": {"lengan-atas-kanan": {"rotation_deg": -105},
                        "lengan-bawah-kanan": {"rotation_deg": -65}},
        "menjangkau": {"lengan-atas-kanan": {"rotation_deg": -75},
                       "lengan-bawah-kanan": {"rotation_deg": 5}},
        "melangkah": {"paha-kiri": {"rotation_deg": -25},
                      "paha-kanan": {"rotation_deg": 25},
                      "betis-kiri": {"rotation_deg": 25}},
        "duduk": {"paha-kiri": {"rotation_deg": -90},
                  "paha-kanan": {"rotation_deg": -90},
                  "betis-kiri": {"rotation_deg": 90},
                  "betis-kanan": {"rotation_deg": 90}},
        "condong-menyilang": {"torso": {"rotation_deg": -12},
                              "lengan-atas-kanan": {"rotation_deg": 62},
                              "lengan-atas-kiri": {"rotation_deg": -62},
                              "lengan-bawah-kanan": {"rotation_deg": -120},
                              "lengan-bawah-kiri": {"rotation_deg": 120}},
    }
    data = {"character_format_version": "1.0.0", "id": "stickman-uji",
            "root_node": "akar", "nodes": nodes, "poses": poses}
    (STICK_DIR / "stickman.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return data


def render_fixture(project, rig_asset: str, instance_id: str, pose: str | None,
                   root: Path, position=(240, 260), scale=1.0, extra_instances=()):
    scene = {
        "id": f"scene-{instance_id}", "duration_frames": 1,
        "instances": [{
            "id": instance_id, "asset": rig_asset, "layer": 0,
            "transform": {"x": position[0], "y": position[1],
                          "scale_x": scale, "scale_y": scale},
        }],
    }
    scene["instances"].extend(extra_instances)
    return render_scene(
        project, scene, root,
        character_poses={instance_id: pose} if pose else None,
    )


def sheet(path: Path, panels, columns: int, cell=(480, 520)):
    rows = (len(panels) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * cell[0], rows * cell[1]), "#e9edf1")
    draw = ImageDraw.Draw(canvas)
    for index, (label, frame) in enumerate(panels):
        x = (index % columns) * cell[0]
        y = (index // columns) * cell[1]
        draw.text((x + 12, y + 7), label, fill="#17212b", font=FONT)
        frame = frame.convert("RGB").resize((cell[0], cell[1] - 30))
        canvas.paste(frame, (x, y + 28))
    canvas.save(path)


# Fixture humanoid berasal dari showcase yang sudah ada; kontrak dan renderer sama.
humanoid_path = HUMANOID_DIR / "pemeran.json"
if not humanoid_path.exists():
    raise RuntimeError("Fixture humanoid belum dibuat oleh render_character_showcase.py.")
humanoid_data = json.loads(humanoid_path.read_text(encoding="utf-8"))
(HUMANOID_DIR / "kursi.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" width="180" height="180" viewBox="0 0 180 180">'
    '<path d="M20 18 L20 96 L150 96 M20 96 L20 170 M150 96 L150 170" '
    'fill="none" stroke="#654b35" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>', encoding="utf-8"
)
humanoid_rig = CharacterRig(CharacterDefinition.from_dict(humanoid_data))

# Tambahkan pose menjangkau yang dihitung oleh solver IK umum, bukan sudut tebakan.
evaluated = {node.id: node for node in humanoid_rig.evaluate()}
shoulder_matrix = evaluated["bahu-kanan"].world_matrix
root_point = (shoulder_matrix[4], shoulder_matrix[5])
solution = solve_two_bone(root_point, (128.0, -18.0), 50.0, 44.0, bend_direction=1)
ik_delta = pose_delta_for_limb(
    humanoid_rig, "lengan-atas-kanan", "lengan-bawah-kanan", solution
)
humanoid_data["poses"]["jangkau-ik"] = {
    node_id: {"rotation_deg": transform.rotation_deg}
    for node_id, transform in ik_delta.items()
}
humanoid_path.write_text(
    json.dumps(humanoid_data, ensure_ascii=False, indent=2), encoding="utf-8"
)
humanoid_rig = CharacterRig(CharacterDefinition.from_dict(humanoid_data))

humanoid_assets = sorted({
    node["asset"] for node in humanoid_data["nodes"] if node.get("asset")
})
project_humanoid = {
    "project": {"width": 480, "height": 480, "fps": 24, "background": "#f2f4f7"},
    "assets": [
        {"id": name, "type": "vector", "source": f"character-fixture/{name}.svg"}
        for name in humanoid_assets
    ] + [
        {"id": "pemeran", "type": "rig", "source": "character-fixture/pemeran.json"},
        {"id": "kursi", "type": "vector", "source": "character-fixture/kursi.svg"},
    ],
}
pose_names = [
    ("Netral", "berdiri-netral"),
    ("Tangan dekat wajah", "tangan-dekat-wajah"),
    ("Menjangkau — IK", "jangkau-ik"),
    ("Mengepal", "mengepal"),
    ("Duduk", "duduk"),
    ("Condong + menyilang", "condong-menyilang"),
]
humanoid_frames = {}
for label, pose_id in pose_names:
    tambahan = ([{"id": "kursi-demo", "asset": "kursi", "layer": -1,
                  "transform": {"x": 290, "y": 350}}] if pose_id == "duduk" else [])
    frame = render_fixture(
        project_humanoid, "pemeran", "humanoid", pose_id, ROOT,
        extra_instances=tambahan,
    )
    humanoid_frames[pose_id] = frame
    frame.save(ROOT / f"flex-humanoid-{pose_id}.png")

# Verifikasi geometris: tangan harus mencapai area wajah, bukan berhenti di dada.
wajah = anchor_asset_from_rig(
    humanoid_rig, "wajah-pose", "kepala", pose_id="tangan-dekat-wajah",
    instance_matrix=(1, 0, 0, 1, 240, 260),
)
tangan = anchor_asset_from_rig(
    humanoid_rig, "tangan-pose", "telapak-kanan", pose_id="tangan-dekat-wajah",
    instance_matrix=(1, 0, 0, 1, 240, 260),
)
jarak_tangan_wajah = hypot(
    resolve_anchor(wajah, "pusat-wajah").x - resolve_anchor(tangan, "palm").x,
    resolve_anchor(wajah, "pusat-wajah").y - resolve_anchor(tangan, "palm").y,
)
if jarak_tangan_wajah > 22:
    raise RuntimeError(
        f"Tangan belum mencapai area wajah: jarak anchor={jarak_tangan_wajah:.2f}px."
    )

# Verifikasi duduk: dua titik panggul bertemu dua titik dudukan kursi.
metadata_panggul = {
    "pusat": AnchorDefinition(
        id="pusat", x=0, y=0, tags=("contact", "support"),
        compatibility=("support",),
    )
}
panggul_kiri = anchor_asset_from_rig(
    humanoid_rig, "panggul-kiri", "pinggul-kiri", pose_id="duduk",
    instance_matrix=(1, 0, 0, 1, 240, 260), metadata=metadata_panggul,
)
panggul_kanan = anchor_asset_from_rig(
    humanoid_rig, "panggul-kanan", "pinggul-kanan", pose_id="duduk",
    instance_matrix=(1, 0, 0, 1, 240, 260), metadata=metadata_panggul,
)
kursi_anchor = AnchorAsset(
    "kursi",
    (
        AnchorDefinition("dudukan-kiri", 60, 96, tags=("contact", "support"),
                         compatibility=("support",), radius=10),
        AnchorDefinition("dudukan-kanan", 96, 96, tags=("contact", "support"),
                         compatibility=("support",), radius=10),
    ),
    world_matrix=(1, 0, 0, 1, 200, 260),
)
kontak_duduk = AnchorInteraction(
    "panggul-di-dudukan",
    (
        AnchorLink("panggul-kiri", "pusat", "kursi", "dudukan-kiri"),
        AnchorLink("panggul-kanan", "pusat", "kursi", "dudukan-kanan"),
    ),
)
pasangan_duduk = validate_interaction(
    kontak_duduk,
    {"panggul-kiri": panggul_kiri, "panggul-kanan": panggul_kanan,
     "kursi": kursi_anchor},
)
(ROOT / "character-pose-contact-validation.json").write_text(
    json.dumps({
        "jarak_tangan_ke_pusat_wajah_px": jarak_tangan_wajah,
        "kontak_duduk": [
            {"sumber": f"{a.asset_id}.{a.anchor_id}",
             "target": f"{b.asset_id}.{b.anchor_id}",
             "jarak_px": hypot(a.x - b.x, a.y - b.y)}
            for a, b in pasangan_duduk
        ],
    }, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)

# Pose menunjuk adalah bukti tangan tambahan di luar enam kategori utama.
frame_menunjuk = render_fixture(project_humanoid, "pemeran", "humanoid", "menunjuk", ROOT)
humanoid_frames["menunjuk"] = frame_menunjuk
frame_menunjuk.save(ROOT / "flex-humanoid-menunjuk.png")

# Fixture stickman memakai CharacterDefinition dan CharacterRig yang sama.
stickman_data = buat_stickman()
stickman_rig = CharacterRig(CharacterDefinition.from_dict(stickman_data))
stickman_assets = sorted({
    node["asset"] for node in stickman_data["nodes"] if node.get("asset")
})
project_stickman = {
    "project": {"width": 480, "height": 480, "fps": 24, "background": "#f2f4f7"},
    "assets": [
        {"id": name, "type": "vector", "source": f"character-flex-fixture/{name}.svg"}
        for name in stickman_assets
    ] + [{"id": "stickman", "type": "rig", "source": "character-flex-fixture/stickman.json"}],
}
stickman_frames = {}
for pose_id in ("netral", "dekat-wajah", "menjangkau", "melangkah", "duduk", "condong-menyilang"):
    frame = render_fixture(
        project_stickman, "stickman", "stickman", pose_id, ROOT,
        position=(240, 230), scale=1.7,
    )
    stickman_frames[pose_id] = frame
    frame.save(ROOT / f"flex-stickman-{pose_id}.png")

# Validasi lima titik kait anatomi untuk kedua bentuk karakter.
mapping_humanoid = {
    "hand_left": ("telapak-kiri", "palm"),
    "hand_right": ("telapak-kanan", "palm"),
    "foot_left": ("sepatu-kiri", "sole"),
    "foot_right": ("sepatu-kanan", "sole"),
    "body_center": ("torso", "center"),
}
# Showcase memiliki titik geometri pada telapak dan sepatu; cek referensi sebelum resolve.
for node_id, anchor_name in mapping_humanoid.values():
    node = next((item for item in humanoid_data["nodes"] if item["id"] == node_id), None)
    if node is None or anchor_name not in node.get("geometry", {}).get("anchors", {}):
        raise RuntimeError(f"Anchor fixture humanoid tidak tersedia: {node_id}.{anchor_name}")
resolve_body_anchors(humanoid_rig, mapping_humanoid)

mapping_stickman = {
    "hand_left": ("tangan-kiri", "palm"),
    "hand_right": ("tangan-kanan", "palm"),
    "foot_left": ("telapak-kiri", "sole"),
    "foot_right": ("telapak-kanan", "sole"),
    "body_center": ("akar", "body_center"),
}
resolve_body_anchors(stickman_rig, mapping_stickman)

# 1. Perbandingan dua rupa pada satu kontrak rig.
sheet(ROOT / "character-flexibility-comparison.png", [
    ("Stickman — CharacterRig yang sama", stickman_frames["netral"]),
    ("Humanoid — CharacterRig yang sama", humanoid_frames["berdiri-netral"]),
], 2, (480, 520))

# 2. Enam kategori pose humanoid.
sheet(ROOT / "character-humanoid-six-poses.png", [
    (label, humanoid_frames[pose_id]) for label, pose_id in pose_names
], 3, (480, 520))

# 3. Lembar rangka, pivot, anchor, dan 4. target IK tangan/kaki dari diagnostik Skia lama.
diagnostic = ROOT / "character-rig-ik-sheet.png"
if not diagnostic.exists():
    raise RuntimeError("Lembar diagnostik rig/IK Skia tidak ditemukan.")
shutil.copyfile(diagnostic, ROOT / "character-rig-anchors-ik.png")

# 5. Detail tangan: crop berasal dari frame Skia; Pillow hanya menyusun bukti.
hand_panels = []
for pose_id, label, bounds in (
    ("mengepal", "Siluet mengepal", (280, 270, 420, 410)),
    ("menunjuk", "Siluet menunjuk", (270, 60, 430, 220)),
):
    frame = humanoid_frames[pose_id]
    hand_panels.append((label, frame.crop(bounds).resize((480, 480))))
sheet(ROOT / "character-hands-fist-point.png", hand_panels, 2, (480, 520))

# 6. Occlusion: lengan menyilang dan torso condong dalam satu komposisi.
sheet(ROOT / "character-occlusion-proof.png", [
    ("Lengan kiri belakang, kanan depan", humanoid_frames["berdiri-netral"]),
    ("Kedua lengan menyilang", humanoid_frames["condong-menyilang"]),
    ("Tangan dekat wajah / leher", humanoid_frames["tangan-dekat-wajah"]),
    ("Paha dan betis saat duduk", humanoid_frames["duduk"]),
], 2, (480, 520))

# Lembar tambahan stickman untuk menunjukkan gerak sederhana pada geometri minimal.
sheet(ROOT / "character-stickman-poses.png", [
    ("Netral", stickman_frames["netral"]),
    ("Tangan dekat wajah", stickman_frames["dekat-wajah"]),
    ("Menjangkau", stickman_frames["menjangkau"]),
    ("Melangkah", stickman_frames["melangkah"]),
    ("Duduk", stickman_frames["duduk"]),
    ("Condong + menyilang", stickman_frames["condong-menyilang"]),
], 3, (480, 520))

print("Bukti fleksibilitas CharacterRig Skia selesai:")
for name in (
    "character-flexibility-comparison.png",
    "character-humanoid-six-poses.png",
    "character-rig-anchors-ik.png",
    "character-hands-fist-point.png",
    "character-occlusion-proof.png",
    "character-stickman-poses.png",
):
    print(f" - {ROOT / name}")
