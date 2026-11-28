"""Render satu lembar diagnostik rig humanoid melalui backend Skia Video2d."""
from __future__ import annotations

import json
from math import degrees, dist
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video2d.characters import (
    CharacterDefinition,
    CharacterRig,
    PoseTransform,
    pose_delta_for_limb,
    resolve_body_anchors,
    solve_two_bone,
)
from video2d.rendering import render_scene

ROOT = Path("benchmark-output")
FIXTURE = ROOT / "character-rig-fixture"
FIXTURE.mkdir(parents=True, exist_ok=True)
KANVAS = (360, 400)
SKALA = 1.12
POSISI = (180, 205)


def tulis_svg(nama: str, width: int, height: int, isi: str) -> None:
    (FIXTURE / f"{nama}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{isi}</svg>',
        encoding="utf-8",
    )


tulis_svg("torso", 70, 100,
          '<path d="M17 2 Q35 -2 53 2 L68 20 L61 94 Q35 98 9 94 L2 20Z" '
          'fill="#39749a" stroke="#234b67" stroke-width="3"/>')
tulis_svg("kepala", 50, 58,
          '<path d="M25 2 C8 2 3 18 5 34 Q8 55 25 57 Q43 54 46 34 C48 17 41 2 25 2Z" '
          'fill="#d9a27e" stroke="#8b604b" stroke-width="2"/>'
          '<circle cx="17" cy="28" r="2.5" fill="#25252b"/><circle cx="33" cy="28" r="2.5" fill="#25252b"/>'
          '<path d="M17 43 Q25 47 33 43" fill="none" stroke="#70443d" stroke-width="2"/>')
tulis_svg("leher", 16, 22, '<rect x="2" y="1" width="12" height="21" rx="4" fill="#d9a27e"/>')
tulis_svg("bahu", 26, 22, '<ellipse cx="13" cy="11" rx="12" ry="10" fill="#39749a"/>')
tulis_svg("lengan", 54, 18, '<rect x="1" y="2" width="52" height="14" rx="7" fill="#d9a27e" stroke="#996b54" stroke-width="1.5"/>')
tulis_svg("lengan_bawah", 46, 16, '<rect x="1" y="2" width="44" height="12" rx="6" fill="#d9a27e" stroke="#996b54" stroke-width="1.5"/>')
tulis_svg("telapak", 20, 24, '<path d="M4 4 Q10 0 16 4 L18 17 Q17 23 10 23 L4 19Z" fill="#d9a27e" stroke="#996b54" stroke-width="1.2"/>')
tulis_svg("kaki_atas", 42, 16, '<rect x="1" y="1" width="40" height="14" rx="6" fill="#344b65"/>')
tulis_svg("kaki_bawah", 40, 14, '<rect x="1" y="1" width="38" height="12" rx="5" fill="#344b65"/>')
tulis_svg("telapak_kaki", 36, 14, '<path d="M2 2 Q13 5 24 5 L33 9 Q35 12 33 13 L3 13Z" fill="#493d39"/>')
tulis_svg("telapak_kaki_kiri", 36, 14, '<g transform="translate(36 0) scale(-1 1)"><path d="M2 2 Q13 5 24 5 L33 9 Q37 12 33 13 L3 13Z" fill="#493d39"/></g>')

nodes: list[dict] = []
connections: list[dict] = []
assets = {
    "torso": (70, 100), "kepala": (50, 58), "leher": (16, 22),
    "bahu": (26, 22), "lengan": (54, 18), "lengan_bawah": (46, 16),
    "telapak": (20, 24), "kaki_atas": (42, 16),
    "kaki_bawah": (40, 14), "telapak_kaki": (36, 14), "telapak_kaki_kiri": (36, 14),
}


def visual(identitas: str, aset: str, induk: str, x: float, y: float,
           ukuran: tuple[int, int], pivot: tuple[float, float],
           anchors: dict | None = None, rotation: float = 0, order: int = 0) -> None:
    width, height = ukuran
    node = {
        "id": identitas, "parent": induk, "asset": aset, "x": x, "y": y,
        "pivot": {"x": pivot[0], "y": pivot[1]},
        "rotation_deg": rotation, "draw_order": order,
        "geometry": {"width": width, "height": height, "anchors": anchors or {}},
    }
    nodes.append(node)


def joint(identitas: str, induk: str, x: float, y: float) -> None:
    nodes.append({
        "id": identitas, "parent": induk, "x": x, "y": y,
        "pivot": {"x": 0, "y": 0}, "draw_order": 0,
        "geometry": {"width": 1, "height": 1,
                     "anchors": {"pusat": {"x": 0, "y": 0}}},
    })


def sambung(induk: str, anchor_induk: str, anak: str, anchor_anak: str) -> None:
    connections.append({
        "parent_node": induk, "parent_anchor": anchor_induk,
        "child_node": anak, "child_anchor": anchor_anak,
    })


nodes.append({
    "id": "pusat", "x": 0, "y": 0, "pivot": {"x": 0, "y": 0},
    "geometry": {"width": 1, "height": 1,
                 "anchors": {"body_center": {"x": 0, "y": 0}}},
})
visual("badan", "torso", "pusat", -35, -50, assets["torso"], (35, 50),
       {"center": {"x": 35, "y": 50}, "bahu_kiri": {"x": 1, "y": 20},
        "bahu_kanan": {"x": 69, "y": 20}, "pinggul_kiri": {"x": 20, "y": 98},
        "pinggul_kanan": {"x": 50, "y": 98}}, order=20)
sambung("pusat", "body_center", "badan", "center")
joint("pangkal-leher", "pusat", 0, -64)
visual("leher", "leher", "pangkal-leher", -8, -8, assets["leher"], (8, 8),
       {"pangkal": {"x": 8, "y": 8}, "kepala": {"x": 8, "y": 10}}, order=30)
sambung("pangkal-leher", "pusat", "leher", "pangkal")
visual("kepala", "kepala", "leher", -17, -48, assets["kepala"], (25, 58),
       {"pangkal": {"x": 25, "y": 58}}, order=40)
sambung("leher", "kepala", "kepala", "pangkal")

for sisi, sx, arah in (("kiri", -34, 180), ("kanan", 34, 0)):
    x_torso = 1 if sisi == "kiri" else 69
    joint(f"bahu-{sisi}", "badan", x_torso, 20)
    sambung("badan", f"bahu_{sisi}", f"bahu-{sisi}", "pusat")
    visual(f"bahu-visual-{sisi}", "bahu", f"bahu-{sisi}", -13, -11,
           assets["bahu"], (13, 11), {"pangkal": {"x": 13, "y": 11}}, order=12)
    sambung(f"bahu-{sisi}", "pusat", f"bahu-visual-{sisi}", "pangkal")
    visual(f"lengan-atas-{sisi}", "lengan", f"bahu-{sisi}", 0, -9,
           assets["lengan"], (0, 9),
           {"pangkal": {"x": 0, "y": 9}, "ujung": {"x": 54, "y": 9}},
           rotation=arah, order=14)
    sambung(f"bahu-{sisi}", "pusat", f"lengan-atas-{sisi}", "pangkal")
    joint(f"siku-{sisi}", f"lengan-atas-{sisi}", 54, 9)
    sambung(f"lengan-atas-{sisi}", "ujung", f"siku-{sisi}", "pusat")
    visual(f"lengan-bawah-{sisi}", "lengan_bawah", f"siku-{sisi}", 0, -8,
           assets["lengan_bawah"], (0, 8),
           {"pangkal": {"x": 0, "y": 8}, "ujung": {"x": 46, "y": 8}},
           order=26)
    sambung(f"siku-{sisi}", "pusat", f"lengan-bawah-{sisi}", "pangkal")
    joint(f"pergelangan-{sisi}", f"lengan-bawah-{sisi}", 46, 8)
    sambung(f"lengan-bawah-{sisi}", "ujung", f"pergelangan-{sisi}", "pusat")
    visual(f"tangan-{sisi}", "telapak", f"pergelangan-{sisi}", -4, -12,
           assets["telapak"], (4, 12),
           {"pangkal": {"x": 4, "y": 12}, "palm": {"x": 14, "y": 12}}, order=28)
    sambung(f"pergelangan-{sisi}", "pusat", f"tangan-{sisi}", "pangkal")

for sisi, hx in (("kiri", -15), ("kanan", 15)):
    x_pinggul = 20 if sisi == "kiri" else 50
    joint(f"pinggul-{sisi}", "badan", x_pinggul, 98)
    sambung("badan", f"pinggul_{sisi}", f"pinggul-{sisi}", "pusat")
    visual(f"paha-{sisi}", "kaki_atas", f"pinggul-{sisi}", 0, -8,
           assets["kaki_atas"], (0, 8),
           {"pangkal": {"x": 0, "y": 8}, "ujung": {"x": 42, "y": 8}},
           rotation=90, order=5)
    sambung(f"pinggul-{sisi}", "pusat", f"paha-{sisi}", "pangkal")
    joint(f"lutut-{sisi}", f"paha-{sisi}", 42, 8)
    sambung(f"paha-{sisi}", "ujung", f"lutut-{sisi}", "pusat")
    visual(f"betis-{sisi}", "kaki_bawah", f"lutut-{sisi}", 0, -7,
           assets["kaki_bawah"], (0, 7),
           {"pangkal": {"x": 0, "y": 7}, "ujung": {"x": 40, "y": 7}},
           order=6)
    sambung(f"lutut-{sisi}", "pusat", f"betis-{sisi}", "pangkal")
    joint(f"pergelangan-kaki-{sisi}", f"betis-{sisi}", 40, 7)
    sambung(f"betis-{sisi}", "ujung", f"pergelangan-kaki-{sisi}", "pusat")
    aset_kaki = "telapak_kaki_kiri" if sisi == "kiri" else "telapak_kaki"
    pivot_kaki = (30, 7) if sisi == "kiri" else (6, 7)
    x_kaki = -pivot_kaki[0]
    anchors_kaki = {
        "pangkal": {"x": pivot_kaki[0], "y": 7},
        "heel": {"x": 31 if sisi == "kiri" else 5, "y": 7},
        "toe": {"x": 3 if sisi == "kiri" else 33, "y": 7},
        "sole": {"x": 18, "y": 13},
    }
    visual(f"kaki-{sisi}", aset_kaki, f"pergelangan-kaki-{sisi}", x_kaki, -7,
           assets[aset_kaki], pivot_kaki, anchors_kaki, rotation=-90, order=7)
    sambung(f"pergelangan-kaki-{sisi}", "pusat", f"kaki-{sisi}", "pangkal")

def delta_pose(nilai: dict) -> dict:
    return {
        node_id: {"rotation_deg": transform.rotation_deg,
                  "x": transform.x, "y": transform.y}
        for node_id, transform in nilai.items()
    }


pose_data = {
    "berdiri": {
        "lengan-atas-kiri": {"rotation_deg": -90},
        "lengan-atas-kanan": {"rotation_deg": 90},
    },
    "angkat_tangan": {
        "lengan-atas-kiri": {"rotation_deg": -90},
        "lengan-atas-kanan": {"rotation_deg": -75},
        "lengan-bawah-kanan": {"rotation_deg": -25},
    },
}
definition_data = {
    "character_format_version": "1.0.0", "id": "humanoid-rig-uji",
    "root_node": "pusat", "nodes": nodes, "poses": pose_data, "connections": connections,
}
rig = CharacterRig(CharacterDefinition.from_dict(definition_data))

# Pose menjangkau: solver dua ruas mengarahkan telapak ke sasaran yang dinyatakan.
solusi_tangan = solve_two_bone((34, -30), (105, -88), 54, 56, bend_direction=1)
pose_jangkau = pose_delta_for_limb(
    rig, "lengan-atas-kanan", "lengan-bawah-kanan", solusi_tangan
)
pose_data["jangkau_ik"] = delta_pose(pose_jangkau)
pose_data["jangkau_ik"]["lengan-atas-kiri"] = {"rotation_deg": -90}

# Pose melangkah memakai IK untuk menempatkan kedua kaki pada sasaran pijakan.
solusi_kiri = solve_two_bone((-15, 48), (-6, 124), 42, 40, bend_direction=1)
solusi_kanan = solve_two_bone((15, 48), (46, 84), 42, 40, bend_direction=-1)
pose_langkah = {}
pose_langkah.update(pose_delta_for_limb(rig, "paha-kiri", "betis-kiri", solusi_kiri))
pose_langkah.update(pose_delta_for_limb(rig, "paha-kanan", "betis-kanan", solusi_kanan))
# Rotasi kaki menjaga telapak mendatar; solver menargetkan anchor sole, bukan sekadar ankle.
pose_langkah["kaki-kiri"] = PoseTransform(
    rotation_deg=90 - degrees(solusi_kiri.lower_angle)
)
pose_langkah["kaki-kanan"] = PoseTransform(
    rotation_deg=90 - degrees(solusi_kanan.lower_angle)
)
pose_langkah["lengan-atas-kiri"] = PoseTransform(rotation_deg=-90)
pose_langkah["lengan-atas-kanan"] = PoseTransform(rotation_deg=90)
pose_data["langkah_ik"] = delta_pose(pose_langkah)

definition_data["poses"] = pose_data
rig_final = CharacterRig(CharacterDefinition.from_dict(definition_data))
mapping = {
    "hand_left": ("tangan-kiri", "palm"),
    "hand_right": ("tangan-kanan", "palm"),
    "foot_left": ("kaki-kiri", "sole"),
    "foot_right": ("kaki-kanan", "sole"),
    "body_center": ("pusat", "body_center"),
}

# Verifikasi forward kinematics pada anchor akhir, bukan hanya sudut solver.
jangkauan_akhir = resolve_body_anchors(rig_final, mapping, "jangkau_ik")
if dist(jangkauan_akhir["hand_right"], solusi_tangan.target) > 1e-5:
    raise RuntimeError("IK tangan tidak mencapai titik sasaran melalui anchor palm.")
pijakan_akhir = resolve_body_anchors(rig_final, mapping, "langkah_ik")
for nama, sasaran in (("foot_left", (-18, 130)), ("foot_right", (58, 90))):
    if dist(pijakan_akhir[nama], sasaran) > 1e-5:
        raise RuntimeError(f"IK pijakan {nama} tidak mencapai anchor sole.")

(FIXTURE / "humanoid.json").write_text(
    json.dumps(definition_data, ensure_ascii=False, indent=2), encoding="utf-8"
)
project = {
    "project": {"width": KANVAS[0], "height": KANVAS[1], "fps": 24, "background": "#f3f5f7"},
    "assets": [
        {"id": key, "type": "vector", "source": f"character-rig-fixture/{key}.svg"}
        for key in assets
    ] + [{"id": "humanoid", "type": "rig", "source": "character-rig-fixture/humanoid.json"}],
}
scene = {
    "id": "uji-rig", "duration_frames": 1,
    "instances": [{
        "id": "tokoh", "asset": "humanoid", "layer": 0,
        "transform": {"x": POSISI[0], "y": POSISI[1], "scale_x": SKALA, "scale_y": SKALA},
    }],
}

# Semua panel karakter berasal dari render_scene, yang memakai backend Skia.
nama_pose = [
    ("Berdiri normal", "berdiri"),
    ("Mengangkat tangan", "angkat_tangan"),
    ("Menjangkau sasaran IK", "jangkau_ik"),
    ("Melangkah / pijakan IK", "langkah_ik"),
]
lembar = Image.new("RGB", (KANVAS[0] * 3, 420 * 2), "#e7ebef")
draw = ImageDraw.Draw(lembar)
font = ImageFont.load_default()


def ke_layar(point: tuple[float, float]) -> tuple[float, float]:
    return POSISI[0] + point[0] * SKALA, POSISI[1] + point[1] * SKALA


for indeks, (judul, pose_id) in enumerate(nama_pose):
    frame = render_scene(project, scene, ROOT, character_poses={"tokoh": pose_id})
    col, row = indeks % 3, indeks // 3
    x0, y0 = col * KANVAS[0], row * 420
    lembar.paste(frame.convert("RGB"), (x0, y0 + 20))
    draw.text((x0 + 12, y0 + 5), judul, fill="#17212b", font=font)

# Panel kelima: rangka, pivot sendi, dan titik kait di atas pose dasar.
frame = render_scene(project, scene, ROOT, character_poses={"tokoh": "berdiri"})
col, row = 1, 1
x0, y0 = col * KANVAS[0], row * 420
lembar.paste(frame.convert("RGB"), (x0, y0 + 20))
draw.text((x0 + 12, y0 + 5), "Rangka / pivot / titik kait", fill="#17212b", font=font)
evaluated = {item.id: item for item in rig_final.evaluate("berdiri")}
for parent, child in [
    ("pusat", "bahu-kiri"), ("pusat", "bahu-kanan"),
    ("bahu-kiri", "siku-kiri"), ("siku-kiri", "pergelangan-kiri"),
    ("bahu-kanan", "siku-kanan"), ("siku-kanan", "pergelangan-kanan"),
    ("pusat", "pinggul-kiri"), ("pusat", "pinggul-kanan"),
    ("pinggul-kiri", "lutut-kiri"), ("lutut-kiri", "pergelangan-kaki-kiri"),
    ("pinggul-kanan", "lutut-kanan"), ("lutut-kanan", "pergelangan-kaki-kanan"),
]:
    a = evaluated[parent].world_matrix
    b = evaluated[child].world_matrix
    p1 = (x0 + POSISI[0] + a[4] * SKALA, y0 + 20 + POSISI[1] + a[5] * SKALA)
    p2 = (x0 + POSISI[0] + b[4] * SKALA, y0 + 20 + POSISI[1] + b[5] * SKALA)
    draw.line((p1, p2), fill="#2878c8", width=3)

node_definitions = {node["id"]: node for node in nodes}
for identitas, item in evaluated.items():
    pivot = node_definitions[identitas].get("pivot", {})
    px_local, py_local = pivot.get("x", 0), pivot.get("y", 0)
    a, b, c, d, tx, ty = item.world_matrix
    pivot_x = a * px_local + c * py_local + tx
    pivot_y = b * px_local + d * py_local + ty
    px = x0 + POSISI[0] + pivot_x * SKALA
    py = y0 + 20 + POSISI[1] + pivot_y * SKALA
    draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill="#e34b4b", outline="#ffffff")

kait = resolve_body_anchors(rig_final, mapping, "berdiri")
for name, point in kait.items():
    px, py = ke_layar(point)
    px += x0
    py += y0 + 20
    draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill="#21a366", outline="#ffffff")
    offset_label = -58 if name.endswith("_right") else 5
    draw.text((px + offset_label, py - 10), name, fill="#17643f", font=font)

# Panel keenam: target IK, titik siku, dan rantai segmen pada pose jangkau.
frame = render_scene(project, scene, ROOT, character_poses={"tokoh": "jangkau_ik"})
col, row = 2, 1
x0, y0 = col * KANVAS[0], row * 420
lembar.paste(frame.convert("RGB"), (x0, y0 + 20))
draw.text((x0 + 12, y0 + 5), "Target IK / siku / ruas", fill="#17212b", font=font)
for point, warna, label in [
    (solusi_tangan.root, "#e34b4b", "pangkal"),
    (solusi_tangan.joint, "#2878c8", "siku IK"),
    (solusi_tangan.target, "#e5a000", "target IK"),
]:
    px, py = ke_layar(point)
    px += x0
    py += y0 + 20
    draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=warna, outline="#ffffff")
    draw.text((px + 6, py - 9), label, fill=warna, font=font)
draw.line(
    [
        (x0 + POSISI[0] + point[0] * SKALA,
         y0 + 20 + POSISI[1] + point[1] * SKALA)
        for point in (solusi_tangan.root, solusi_tangan.joint, solusi_tangan.target)
    ],
    fill="#2878c8", width=3,
)

keluaran = ROOT / "character-rig-ik-sheet.png"
lembar.save(keluaran)
print(f"Bukti lembar rig Skia tersimpan: {keluaran}")
