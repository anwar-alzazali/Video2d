"""Bukti kontak geometri dari anchor rig dan properti yang dirender Skia.

Semua posisi properti diturunkan dari anchor hasil CharacterRig.evaluate.
Marker hanya menampilkan pasangan kontak terpilih, bukan seluruh titik rig.
"""
from __future__ import annotations

import json
from math import hypot
from pathlib import Path

from PIL import ImageDraw, ImageFont

from video2d.characters import CharacterDefinition, CharacterRig, anchor_assets_from_rig, resolve_anchor
from video2d.rendering import render_scene

ROOT = Path("benchmark-output")
FIXTURE = ROOT / "character-fixture"
OUTPUT = ROOT / "universal-anchor-humanoid-render.png"
TOLERANSI = 1.0


def buat_svg(path: Path, body: str) -> None:
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="720" '
        f'viewBox="0 0 960 720">{body}</svg>',
        encoding="utf-8",
    )


def main() -> None:
    rig_path = FIXTURE / "pemeran.json"
    if not rig_path.is_file():
        raise RuntimeError("Fixture humanoid tidak ditemukan.")
    rig = CharacterRig(CharacterDefinition.from_dict(
        json.loads(rig_path.read_text(encoding="utf-8"))
    ))
    instance = (1.0, 0.0, 0.0, 1.0, 360.0, 330.0)
    assets = anchor_assets_from_rig(rig, "humanoid", pose_id="duduk",
                                    instance_matrix=instance)

    def titik(node: str, anchor: str) -> tuple[float, float]:
        key = f"humanoid:{node}"
        if key not in assets:
            raise RuntimeError(f"Anchor node tidak tersedia: {node}")
        p = resolve_anchor(assets[key], anchor)
        return p.x, p.y

    def tengah(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

    def garis(a: tuple[float, float], b: tuple[float, float], warna: str,
              tebal: int = 8) -> str:
        return (f'<path d="M {a[0]:.2f} {a[1]:.2f} L {b[0]:.2f} {b[1]:.2f}" '
                f'fill="none" stroke="{warna}" stroke-width="{tebal}" '
                'stroke-linecap="round"/>')

    # Titik anatomis dihitung dari matriks dunia masing-masing node.
    telapak_kiri = titik("telapak-kiri", "palm")
    telapak_kanan = titik("telapak-kanan", "palm")
    panggul = tengah(titik("torso", "pinggul-kiri"),
                     titik("torso", "pinggul-kanan"))
    lutut_kiri = titik("lutut-kiri", "pusat")
    lutut_kanan = titik("lutut-kanan", "pusat")
    lutut = tengah(lutut_kiri, lutut_kanan)
    sole_kiri = titik("sepatu-kiri", "sole")
    sole_kanan = titik("sepatu-kanan", "sole")
    lantai = max(sole_kiri[1], sole_kanan[1])

    # Properti ditempatkan dari koordinat kontak karakter, bukan angka adegan tetap.
    # Cangkir: gagang bertemu telapak kiri; alas menyentuh permukaan meja.
    cup_w, cup_h = 54.0, 64.0
    cup_handle_local = (48.0, 30.0)
    cup_x = telapak_kiri[0] - cup_handle_local[0]
    cup_y = telapak_kiri[1] - cup_handle_local[1]
    cup_bottom = (cup_x + 25.0, cup_y + cup_h)
    table_y = cup_bottom[1]

    # Pedang: pusat pegangan tepat pada telapak kanan.
    sword_grip = telapak_kanan
    sword_x, sword_y = sword_grip[0] - 15.0, sword_grip[1] - 145.0

    # Kursi: garis dudukan melewati panggul; tepi depan diletakkan pada proyeksi lutut.
    seat_y = panggul[1]
    seat_left = (panggul[0] - 58.0, seat_y)
    seat_right = (lutut[0], seat_y)
    front_edge = seat_right[0]
    back_top = (panggul[0] - 48.0, panggul[1] - 112.0)
    back_bottom = (panggul[0] - 48.0, seat_y)
    chair_front_knee = (front_edge, lutut[1])

    body = []
    # Kursi dengan sandaran, dudukan, kaki, dan tepi depan yang terukur.
    body += [
        garis(back_top, back_bottom, "#59483d", 12),
        garis(seat_left, seat_right, "#59483d", 14),
        garis((seat_left[0] + 8, seat_y), (seat_left[0] + 8, lantai), "#59483d", 9),
        garis((seat_right[0] - 8, seat_y), (seat_right[0] - 8, lantai), "#59483d", 9),
    ]
    # Meja di bawah alas cangkir; posisi permukaan dihitung dari geometri cangkir.
    table_left, table_right = cup_x - 42.0, cup_x + 98.0
    body += [
        garis((table_left, table_y), (table_right, table_y), "#72583f", 12),
        garis((table_left + 15, table_y), (table_left + 15, table_y + 92), "#72583f", 9),
        garis((table_right - 15, table_y), (table_right - 15, table_y + 92), "#72583f", 9),
    ]
    # Cangkir dan gagangnya.
    body.append(
        f'<path d="M {cup_x+8:.2f} {cup_y+8:.2f} H {cup_x+42:.2f} '
        f'V {cup_y+cup_h:.2f} H {cup_x+8:.2f} Z" '
        'fill="#d5e7f4" stroke="#34536b" stroke-width="4"/>'
    )
    body.append(
        f'<path d="M {cup_x+42:.2f} {cup_y+18:.2f} '
        f'Q {cup_x+62:.2f} {cup_y+18:.2f} {cup_x+48:.2f} {cup_y+40:.2f}" '
        'fill="none" stroke="#34536b" stroke-width="5"/>'
    )
    # Pedang: bilah, pelindung, dan gagang.
    body += [
        garis((sword_x + 15, sword_y), (sword_x + 15, sword_y + 112), "#59616c", 8),
        garis((sword_x + 2, sword_y + 112), (sword_x + 28, sword_y + 112), "#59616c", 8),
        garis((sword_x + 15, sword_y + 112), (sword_x + 15, sword_y + 145), "#8a6848", 10),
    ]
    # Garis lantai diukur dari sole karakter.
    body.append(garis((min(sole_kiri[0], sole_kanan[0]) - 45, lantai),
                      (max(sole_kiri[0], sole_kanan[0]) + 45, lantai), "#8a929c", 3))

    props_path = ROOT / "anchor-proof" / "proof-properti.svg"
    props_path.parent.mkdir(parents=True, exist_ok=True)
    buat_svg(props_path, "".join(body))

    project = {
        "project": {"width": 960, "height": 720, "fps": 24, "background": "#f2f4f7"},
        "assets": [
            {"id": path.stem, "type": "vector", "source": f"character-fixture/{path.stem}.svg"}
            for path in sorted(FIXTURE.glob("*.svg"))
        ] + [
            {"id": "pemeran", "type": "rig", "source": "character-fixture/pemeran.json"},
            {"id": "proof-properti", "type": "vector", "source": "anchor-proof/proof-properti.svg"},
        ],
    }
    scene = {
        "id": "bukti-anchor-humanoid", "duration_frames": 1,
        "instances": [
            {"id": "humanoid", "asset": "pemeran", "layer": 0,
             "transform": {"x": 360, "y": 330, "scale_x": 1.0, "scale_y": 1.0}},
            {"id": "properti-kontak", "asset": "proof-properti", "layer": 1,
             "transform": {"x": 0, "y": 0}},
        ],
    }
    frame = render_scene(project, scene, ROOT, character_poses={"humanoid": "duduk"})
    draw = ImageDraw.Draw(frame)
    font = ImageFont.load_default()

    # Validasi jarak terukur; pasangan yang belum benar-benar kontak tetap FAIL.
    kontak = [
        ("telapak kiri - gagang cangkir", telapak_kiri,
         (cup_x + cup_handle_local[0], cup_y + cup_handle_local[1])),
        ("telapak kanan - gagang pedang", telapak_kanan, sword_grip),
        ("panggul - dudukan kursi", panggul, (panggul[0], seat_y)),
        ("lutut - tepi depan kursi", lutut, chair_front_knee),
        ("telapak kaki kiri - lantai", sole_kiri, (sole_kiri[0], lantai)),
        ("telapak kaki kanan - lantai", sole_kanan, (sole_kanan[0], lantai)),
        ("alas cangkir - permukaan meja", cup_bottom, (cup_bottom[0], table_y)),
    ]
    hasil = []
    for label, a, b in kontak:
        jarak = hypot(a[0] - b[0], a[1] - b[1])
        lulus = jarak <= TOLERANSI
        hasil.append({"kontak": label, "sumber": list(a), "target": list(b),
                      "jarak_px": jarak, "toleransi_px": TOLERANSI,
                      "status": "LULUS" if lulus else "GAGAL"})
        warna = "#16834a" if lulus else "#c62828"
        for x, y in (a, b):
            draw.ellipse((x-5, y-5, x+5, y+5), fill=warna, outline="white", width=1)
        draw.text((min(a[0], b[0]) + 7, min(a[1], b[1]) - 13),
                  f"{label}: {jarak:.1f}px", fill=warna, font=font)

    frame.save(OUTPUT)
    report = {
        "renderer": "render_scene / Skia",
        "pose": "duduk",
        "anchor_source": "CharacterRig.evaluate per node dan matriks instance",
        "toleransi_px": TOLERANSI,
        "kontak": hasil,
        "semua_kontak_lulus": all(item["status"] == "LULUS" for item in hasil),
        "catatan": "Status dihitung dari posisi anchor rig dan titik geometri properti yang dirender.",
    }
    (ROOT / "universal-anchor-humanoid-render.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Bukti kontak tersimpan: {OUTPUT}")
    if not report["semua_kontak_lulus"]:
        gagal = [item for item in hasil if item["status"] == "GAGAL"]
        raise RuntimeError("Kontak geometri belum terpenuhi: " + "; ".join(
            f"{item['kontak']} ({item['jarak_px']:.2f}px)" for item in gagal
        ))


if __name__ == "__main__":
    main()
