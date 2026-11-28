"""Artefak Skia: pembuktian Universal Anchor melalui sidecar, Registry, dan Scene."""

from __future__ import annotations

import json
from pathlib import Path

import skia

from video2d.assets import AssetRegistry, anchor_asset_for_instance
from video2d.scene import Scene
from video2d.titik_kait import AnchorInteraction, AnchorLink, resolve_anchor, validate_interaction


ASSETS = {
    "stickman": [
        ("tangan", 95, 75, "grip", 1, 0),
        ("kaki-kiri", 42, 160, "support", 1, 8),
        ("kaki-kanan", 78, 160, "support", 1, 8),
    ],
    "humanoid": [
        ("tangan", 90, 75, "grip", 1, 0),
        ("panggul", 55, 145, "support", 1, 0),
        ("punggung", 50, 90, "support", 1, 0),
        ("belakang-lutut-kiri", 105, 145, "support", 1, 8),
        ("kaki-kiri", 90, 250, "support", 1, 8),
        ("kaki-kanan", 120, 250, "support", 1, 8),
    ],
    "cangkir": [
        ("pegangan", 8, 30, "grip", 1, 0),
        ("dasar", 30, 58, "support", 2, 8),
    ],
    "pedang": [("gagang", 10, 80, "grip", 1, 0)],
    "kursi": [
        ("dudukan", 55, 145, "support", 1, 12),
        ("sandaran", 50, 90, "support", 1, 8),
        ("tepi-depan-dudukan", 105, 145, "support", 1, 8),
    ],
    "meja": [("permukaan", 30, 58, "support", 4, 18)],
    "lantai": [
        ("pijakan-kiri", 0, 0, "support", None, 12),
        ("pijakan-kanan", 30, 0, "support", None, 12),
    ],
}


def _buat_registry(root: Path) -> AssetRegistry:
    project_assets = []
    for asset_id, anchors in ASSETS.items():
        source = f"{asset_id}.svg"
        (root / source).write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="280"></svg>',
            encoding="utf-8",
        )
        sidecar = {
            "asset_id": asset_id,
            "geometry": {
                "width": 120, "height": 280,
                "origin": {"x": 0, "y": 0},
                "pivot": {"x": 0, "y": 0},
            },
            "anchors": [
                {
                    "id": name,
                    "position": {"x": x, "y": y},
                    "tags": ["contact", category],
                    "compatibility": [category],
                    "radius": radius,
                    "max_connections": capacity,
                    "metadata": {"fixture": asset_id, "role": name},
                }
                for name, x, y, category, capacity, radius in anchors
            ],
        }
        (root / f"{source}.anchors.json").write_text(
            json.dumps(sidecar, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        project_assets.append({"id": asset_id, "type": "vector", "source": source})
    return AssetRegistry.from_project({"assets": project_assets}, root)


def _paint(color, width=4, style=skia.Paint.kStroke_Style):
    return skia.Paint(
        AntiAlias=True, Color=color, StrokeWidth=width, Style=style,
    )


def _line(canvas, p1, p2, color=skia.ColorBLACK, width=5):
    canvas.drawLine(p1[0], p1[1], p2[0], p2[1], _paint(color, width))


def _text(canvas, value, x, y, font, color=skia.ColorBLACK):
    canvas.drawString(value, x, y, font, _paint(color, 1, skia.Paint.kFill_Style))


def _anchor_dot(canvas, point, label, font, color=skia.ColorRED, offset=(8, -8)):
    canvas.drawCircle(point.x, point.y, 5, _paint(color, 1, skia.Paint.kFill_Style))
    _text(canvas, label, point.x + offset[0], point.y + offset[1], font, color)


def _stickman(canvas, x, y):
    _line(canvas, (x + 60, y + 42), (x + 60, y + 125), skia.ColorBLACK, 8)
    _line(canvas, (x + 60, y + 65), (x + 60, y + 65), skia.ColorBLACK, 8)
    _line(canvas, (x + 60, y + 65), (x + 60, y + 65), skia.ColorBLACK, 8)
    # Lengan menekuk: siku turun, lengan bawah mengarah ke pegangan cangkir.
    _line(canvas, (x + 60, y + 65), (x + 78, y + 100), skia.ColorBLACK, 6)
    _line(canvas, (x + 78, y + 100), (x + 95, y + 75), skia.ColorBLACK, 6)
    # Telapak dan jari membungkus pegangan, bukan menutupi badan cangkir.
    canvas.drawCircle(x + 95, y + 75, 7, _paint(skia.ColorBLACK, 2, skia.Paint.kFill_Style))
    _line(canvas, (x + 96, y + 69), (x + 103, y + 66), skia.ColorBLACK, 2)
    _line(canvas, (x + 100, y + 73), (x + 106, y + 72), skia.ColorBLACK, 2)
    _line(canvas, (x + 99, y + 78), (x + 105, y + 80), skia.ColorBLACK, 2)
    _line(canvas, (x + 60, y + 65), (x + 25, y + 95), skia.ColorBLACK, 6)
    _line(canvas, (x + 60, y + 125), (x + 42, y + 160), skia.ColorBLACK, 6)
    _line(canvas, (x + 60, y + 125), (x + 78, y + 160), skia.ColorBLACK, 6)
    canvas.drawCircle(x + 60, y + 22, 18, _paint(skia.ColorBLACK, 5))


def _humanoid(canvas, x, y):
    canvas.drawOval(skia.Rect.MakeXYWH(x + 39, y + 5, 38, 43),
                    _paint(skia.ColorBLACK, 3, skia.Paint.kFill_Style))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(x + 35, y + 52, 42, 92), 14, 14,
                         _paint(skia.ColorBLUE, 2, skia.Paint.kFill_Style))
    _line(canvas, (x + 48, y + 65), (x + 90, y + 75), skia.ColorBLACK, 9)
    _line(canvas, (x + 48, y + 65), (x + 25, y + 115), skia.ColorBLACK, 9)
    _line(canvas, (x + 48, y + 140), (x + 38, y + 250), skia.ColorBLACK, 11)
    _line(canvas, (x + 68, y + 140), (x + 72, y + 250), skia.ColorBLACK, 11)


def _cup(canvas, x, y):
    canvas.drawRoundRect(skia.Rect.MakeXYWH(x + 10, y + 10, 40, 48), 5, 5,
                         _paint(skia.ColorBLUE, 4))
    canvas.drawCircle(x + 8, y + 30, 11, _paint(skia.ColorBLUE, 4))


def _sword(canvas, x, y):
    _line(canvas, (x + 10, y + 80), (x + 10, y + 5), skia.ColorDKGRAY, 8)
    _line(canvas, (x - 7, y + 18), (x + 27, y + 18), skia.ColorDKGRAY, 5)
    _line(canvas, (x + 10, y + 18), (x + 10, y + 80), skia.ColorRED, 4)


def _chair(canvas, x, y):
    _line(canvas, (x + 20, y + 90), (x + 20, y + 145), skia.ColorDKGRAY, 9)
    _line(canvas, (x + 20, y + 145), (x + 105, y + 145), skia.ColorDKGRAY, 9)
    # Tepi depan dudukan berada tepat di belakang lipatan lutut.
    _line(canvas, (x + 105, y + 145), (x + 105, y + 180), skia.ColorDKGRAY, 9)
    _line(canvas, (x + 90, y + 145), (x + 90, y + 260), skia.ColorDKGRAY, 9)
    _line(canvas, (x + 20, y + 145), (x + 10, y + 260), skia.ColorDKGRAY, 9)
    _line(canvas, (x + 20, y + 90), (x + 90, y + 90), skia.ColorDKGRAY, 9)


def _humanoid_sitting(canvas, x, y):
    canvas.drawOval(skia.Rect.MakeXYWH(x + 39, y + 5, 38, 43),
                    _paint(skia.ColorBLACK, 3, skia.Paint.kFill_Style))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(x + 35, y + 52, 42, 92), 14, 14,
                         _paint(skia.ColorBLUE, 2, skia.Paint.kFill_Style))
    _line(canvas, (x + 48, y + 65), (x + 90, y + 75), skia.ColorBLACK, 9)
    _line(canvas, (x + 48, y + 65), (x + 25, y + 115), skia.ColorBLACK, 9)
    # Paha menekuk ke depan, lalu betis turun ke dua titik pijak.
    _line(canvas, (x + 55, y + 145), (x + 105, y + 145), skia.ColorBLACK, 11)
    _line(canvas, (x + 105, y + 145), (x + 105, y + 250), skia.ColorBLACK, 11)
    _line(canvas, (x + 55, y + 145), (x + 120, y + 145), skia.ColorBLACK, 11)
    _line(canvas, (x + 120, y + 145), (x + 120, y + 250), skia.ColorBLACK, 11)


def _table(canvas, x, y):
    _line(canvas, (x, y + 58), (x + 120, y + 58), skia.ColorDKGRAY, 9)
    _line(canvas, (x + 15, y + 58), (x + 15, y + 140), skia.ColorDKGRAY, 8)
    _line(canvas, (x + 105, y + 58), (x + 105, y + 140), skia.ColorDKGRAY, 8)


def main():
    output = Path("benchmark-output")
    output.mkdir(parents=True, exist_ok=True)
    fixture_root = output / "universal-anchor-fixture"
    fixture_root.mkdir(parents=True, exist_ok=True)
    registry = _buat_registry(fixture_root)

    scene = Scene.from_dict({
        "id": "demonstrasi-anchor-universal",
        "duration_frames": 1,
        "instances": [
            {"id": "stickman-01", "asset": "stickman", "layer": 0,
             "transform": {"x": 70, "y": 105}},
            {"id": "cangkir-stickman", "asset": "cangkir", "layer": 1,
             "transform": {"x": 157, "y": 150}},
            {"id": "humanoid-pedang", "asset": "humanoid", "layer": 2,
             "transform": {"x": 390, "y": 100}},
            {"id": "pedang-01", "asset": "pedang", "layer": 3,
             "transform": {"x": 470, "y": 95}},
            {"id": "humanoid-duduk", "asset": "humanoid", "layer": 4,
             "transform": {"x": 790, "y": 100}},
            {"id": "kursi-01", "asset": "kursi", "layer": 5,
             "transform": {"x": 790, "y": 100}},
            {"id": "lantai-01", "asset": "lantai", "layer": 6,
             "transform": {"x": 880, "y": 350}},
            {"id": "cangkir-meja", "asset": "cangkir", "layer": 7,
             "transform": {"x": 1100, "y": 160}},
            {"id": "meja-01", "asset": "meja", "layer": 8,
             "transform": {"x": 1100, "y": 160}},
            {"id": "cangkir-instance-kedua", "asset": "cangkir", "layer": 9,
             "transform": {"x": 1260, "y": 160, "rotation_deg": 20, "scale_x": 1.2, "scale_y": 0.8}},
        ],
    })
    instances = {
        item.id: anchor_asset_for_instance(registry.get(item.asset_id), item)
        for item in scene.ordered_instances()
    }

    interaction = AnchorInteraction("semua-skenario", (
        AnchorLink("stickman-01", "tangan", "cangkir-stickman", "pegangan"),
        AnchorLink("humanoid-pedang", "tangan", "pedang-01", "gagang"),
        AnchorLink("humanoid-duduk", "panggul", "kursi-01", "dudukan"),
        AnchorLink("humanoid-duduk", "punggung", "kursi-01", "sandaran"),
        AnchorLink("humanoid-duduk", "belakang-lutut-kiri", "kursi-01", "tepi-depan-dudukan"),
        AnchorLink("humanoid-duduk", "kaki-kiri", "lantai-01", "pijakan-kiri"),
        AnchorLink("humanoid-duduk", "kaki-kanan", "lantai-01", "pijakan-kanan"),
        AnchorLink("cangkir-meja", "dasar", "meja-01", "permukaan"),
    ))
    pairs = validate_interaction(interaction, instances)
    for source, target in pairs:
        if abs(source.x - target.x) > 0.01 or abs(source.y - target.y) > 0.01:
            raise RuntimeError(f"Anchor tidak berimpit: {source} != {target}")

    width, height = 1500, 920
    surface = skia.Surface(width, height)
    canvas = surface.getCanvas()
    canvas.clear(skia.ColorWHITE)
    title = skia.Font(None, 30)
    heading = skia.Font(None, 22)
    label = skia.Font(None, 15)
    _text(canvas, "Universal Anchor — sidecar → Asset Registry → Scene Instance → ResolvedAnchor",
          28, 38, title)

    # Panel 1: stickman dan cangkir.
    _text(canvas, "A. Pegang cangkir", 35, 82, heading)
    _stickman(canvas, 70, 105)
    _cup(canvas, 157, 150)
    hand = resolve_anchor(instances["stickman-01"], "tangan")
    handle = resolve_anchor(instances["cangkir-stickman"], "pegangan")
    _anchor_dot(canvas, hand, "genggaman ↔ pegangan", label, skia.ColorRED, (-55, -18))

    # Panel 2: humanoid dan pedang.
    _text(canvas, "B. Pegang pedang", 370, 82, heading)
    _humanoid(canvas, 390, 100)
    _sword(canvas, 470, 95)
    hand = resolve_anchor(instances["humanoid-pedang"], "tangan")
    grip = resolve_anchor(instances["pedang-01"], "gagang")
    _anchor_dot(canvas, hand, "tangan ↔ gagang", label, skia.ColorRED, (10, -18))

    # Panel 3: duduk, sandaran, dan dua kaki di lantai.
    _text(canvas, "C. Duduk dan bertumpu", 760, 82, heading)
    _chair(canvas, 790, 100)
    _humanoid_sitting(canvas, 790, 100)
    _line(canvas, (850, 350), (1040, 350), skia.ColorGRAY, 5)
    kontak_duduk = (
        ("panggul", "panggul ↔ dudukan"),
        ("punggung", "punggung ↔ sandaran"),
        ("belakang-lutut-kiri", "belakang lutut ↔ tepi depan kursi"),
        ("kaki-kiri", "kaki kiri ↔ lantai"),
        ("kaki-kanan", "kaki kanan ↔ lantai"),
    )
    for indeks, (aid, caption) in enumerate(kontak_duduk):
        _text(canvas, caption, 760, 390 + indeks * 18, label)
    for aid in ("panggul", "punggung", "belakang-lutut-kiri", "kaki-kiri", "kaki-kanan"):
        point = resolve_anchor(instances["humanoid-duduk"], aid)
        offset = (10, -10) if aid in ("panggul", "punggung") else ((-75, 18) if aid == "belakang-lutut-kiri" else ((-48, 26) if aid == "kaki-kiri" else (12, 26)))
        _anchor_dot(canvas, point, aid, label, skia.ColorMAGENTA, offset)

    # Panel 4: benda di permukaan meja dan pemakaian ulang instance.
    _text(canvas, "D. Cangkir di meja", 1080, 82, heading)
    _table(canvas, 1090, 160)
    _cup(canvas, 1100, 160)
    _cup(canvas, 1260, 160)
    base = resolve_anchor(instances["cangkir-meja"], "dasar")
    top = resolve_anchor(instances["meja-01"], "permukaan")
    _anchor_dot(canvas, base, "dasar ↔ permukaan", label, skia.ColorGREEN, (10, 28))
    second = resolve_anchor(instances["cangkir-instance-kedua"], "pegangan")
    _anchor_dot(canvas, second, "instance kedua", label, skia.ColorBLUE)

    # Panel 5: lokal vs dunia dan transformasi.
    _text(canvas, "E. Koordinat lokal dan transformasi instance", 35, 510, heading)
    _text(canvas, "Anchor lokal cangkir: (8, 30)", 45, 548, label)
    local_anchor = registry.get("cangkir").anchors[0]
    _text(canvas, f"ID sidecar: {local_anchor.id} | tag: {', '.join(local_anchor.tags)}",
          45, 572, label)
    examples = [
        ("translasi", {"x": 100, "y": 650}),
        ("rotasi 90°", {"x": 250, "y": 650, "rotation_deg": 90}),
        ("skala 2×0.5", {"x": 400, "y": 650, "scale_x": 2, "scale_y": 0.5}),
        ("gabungan", {"x": 550, "y": 650, "rotation_deg": 35, "scale_x": 1.5, "scale_y": 0.7}),
    ]
    transform_scene = Scene.from_dict({
        "id": "transformasi", "duration_frames": 1,
        "instances": [
            {"id": f"uji-{index}", "asset": "cangkir", "layer": index,
             "transform": transform}
            for index, (_, transform) in enumerate(examples)
        ],
    })
    transform_report = []
    for index, (caption, instance) in enumerate(zip(examples, transform_scene.instances)):
        resolved_asset = anchor_asset_for_instance(registry.get("cangkir"), instance)
        resolved = resolve_anchor(resolved_asset, "pegangan")
        px = 100 + index * 150
        canvas.drawRect(skia.Rect.MakeXYWH(px, 650, 65, 55),
                        _paint(skia.ColorBLUE, 2))
        canvas.drawCircle(resolved.x, resolved.y, 5,
                          _paint(skia.ColorRED, 1, skia.Paint.kFill_Style))
        _text(canvas, caption[0], px - 5, 630, label)
        _text(canvas, f"({resolved.x:.1f}, {resolved.y:.1f})",
              px - 12, 730, label)
        transform_report.append({
            "scenario": caption[0],
            "world_matrix": list(resolved_asset.world_matrix),
            "anchor_local": [local_anchor.x, local_anchor.y],
            "anchor_world": [resolved.x, resolved.y],
            "orientation_world_deg": resolved.orientation_deg,
        })

    _text(canvas, "Validasi pasangan koneksi: 8/8 | kontak anatomi duduk dan genggaman ditambahkan",
          35, 840, heading, skia.ColorGREEN)
    _text(canvas, "Radius kontak dan kapasitas berasal dari metadata sidecar; solver global multi-anchor tidak dijalankan.",
          35, 870, label)

    encoded = surface.makeImageSnapshot().encodeToData()
    if encoded is None:
        raise RuntimeError("Skia gagal menghasilkan lembar Universal Anchor.")
    (output / "universal-anchor-connections.png").write_bytes(bytes(encoded))

    report = {
        "pipeline": "sidecar -> AssetRegistry -> SceneInstance -> AnchorAsset -> ResolvedAnchor",
        "interaksi": interaction.id,
        "jumlah_pasangan_valid": len(pairs),
        "pasangan": [
            {
                "sumber": f"{source.asset_id}.{source.anchor_id}",
                "target": f"{target.asset_id}.{target.anchor_id}",
                "posisi_sumber": [source.x, source.y],
                "posisi_target": [target.x, target.y],
                "jarak": ((source.x-target.x)**2 + (source.y-target.y)**2)**0.5,
            }
            for source, target in pairs
        ],
        "transformasi": transform_report,
        "instance_cangkir": {
            "pertama": instances["cangkir-meja"].id,
            "kedua": instances["cangkir-instance-kedua"].id,
            "definisi_aset_sama": (
                scene.instances[7].asset_id == scene.instances[9].asset_id
            ),
            "transformasi_dunia_independen": (
                instances["cangkir-meja"].world_matrix
                != instances["cangkir-instance-kedua"].world_matrix
            ),
        },
        "catatan": (
            "Anchor genggaman cangkir dan kontak belakang lutut ditambahkan ke fixture. "
            "Semua titik anchor dimuat dari sidecar melalui AssetRegistry dan "
            "SceneInstance. Bentuk karakter dan properti digambar langsung dengan Skia. "
            "validate_interaction memvalidasi pasangan, bukan solver global."
        ),
    }
    (output / "universal-anchor-connections.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
