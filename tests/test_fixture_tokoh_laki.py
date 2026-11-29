import hashlib
import json
import os

import pytest
from pathlib import Path

from video2d.characters import CharacterDefinition, CharacterRig, resolve_body_anchors
from video2d.assets import AssetRegistry
from video2d.rendering import render_scene


def test_fixture_tokoh_laki_memuat_rig_dan_render_skia(tmp_path):
    """Uji ujung-ke-ujung delapan bagian tubuh, hierarki rig, dan Skia."""
    from scripts.bangun_fixture_tokoh_laki import build

    root = tmp_path / "fixture"
    build(root)
    karakter = root / "tokoh" / "character.json"
    definisi = CharacterDefinition.from_dict(
        json.loads(karakter.read_text(encoding="utf-8"))
    )
    rig = CharacterRig(definisi)

    assert definisi.id == "tokoh-laki"
    assert len(definisi.nodes) == 12
    assert len(definisi.poses) == 1
    assert [pose.id for pose in definisi.poses] == ["netral"]

    bagian = {
        "badan", "kepala", "lengan-atas", "lengan-bawah",
        "tangan-kiri", "tangan-kanan", "paha", "betis",
    }
    assert {node.asset_id for node in definisi.nodes} == bagian
    assert len(rig.evaluate("netral")) == 12

    project = {
        "project": {"width": 540, "height": 960, "fps": 24, "background": "#ffffff"},
        "assets": [
            {"id": "latar", "type": "vector", "source": "latar.svg"},
            {"id": "tokoh-laki", "type": "rig", "source": "tokoh/character.json"},
            *[
                {"id": nama, "type": "vector", "source": f"tokoh/{nama}.svg"}
                for nama in sorted(bagian)
            ],
        ],
    }
    registry = AssetRegistry.from_project(project, root)
    rig.validate_assets(registry)

    # Tempatkan rig dengan menyelaraskan anchor telapak ke bidang tanah.
    # Ini menguji kontak geometris; bukan koordinat root hasil tebakan.
    titik_kaki = resolve_body_anchors(rig, {
        "telapak_kiri": ("betis-kiri", "telapak"),
        "telapak_kanan": ("betis-kanan", "telapak"),
    })
    garis_tanah = 800.0
    assert titik_kaki["telapak_kiri"][1] == pytest.approx(
        titik_kaki["telapak_kanan"][1], abs=0.01
    )
    posisi_tokoh_y = garis_tanah - titik_kaki["telapak_kiri"][1]

    scene = {
        "id": "uji-tokoh-laki",
        "duration_frames": 1,
        "instances": [
            {"id": "latar-01", "asset": "latar", "layer": 0,
             "transform": {"x": 270, "y": 480}},
            {"id": "tokoh-utama", "asset": "tokoh-laki", "layer": 1,
             "transform": {"x": 270, "y": posisi_tokoh_y}},
        ],
    }
    # Kedua anchor telapak harus tepat berada pada garis tanah setelah
    # transformasi instance diterapkan.
    assert titik_kaki["telapak_kiri"][1] + posisi_tokoh_y == pytest.approx(garis_tanah)
    assert titik_kaki["telapak_kanan"][1] + posisi_tokoh_y == pytest.approx(garis_tanah)

    frame = render_scene(
        project, scene, root, character_poses={"tokoh-utama": "netral"}
    )
    ulang = render_scene(
        project, scene, root, character_poses={"tokoh-utama": "netral"}
    )
    assert frame.size == (540, 960)
    assert frame.mode == "RGBA"
    assert frame.tobytes() == ulang.tobytes()
    digest = hashlib.sha256(frame.tobytes()).hexdigest()

    # Karakter harus benar-benar muncul di atas latar, bukan sekadar frame kosong.
    latar = render_scene(
        {"project": project["project"], "assets": [project["assets"][0]]},
        {"id": "latar-saja", "duration_frames": 1, "instances": [
            {"id": "latar-01", "asset": "latar", "layer": 0,
             "transform": {"x": 270, "y": 480}},
        ]},
        root,
    )
    assert frame.tobytes() != latar.tobytes()
    # Keempat sudut harus memakai latar penuh, bukan setengah kanvas yang terpotong.
    for titik in ((10, 10), (530, 10), (10, 950), (530, 950)):
        assert frame.getpixel(titik) == latar.getpixel(titik)

    lokasi = os.environ.get("VIDEO2D_TOKOH_FIXTURE_OUTPUT")
    if lokasi:
        tujuan = Path(lokasi)
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        frame.save(tujuan, format="PNG")
        tujuan.with_suffix(".json").write_text(json.dumps({
            "backend": "video2d.rendering.render_scene (Skia)",
            "fixture": "tokoh-laki",
            "character_id": definisi.id,
            "node_count": len(definisi.nodes),
            "asset_parts": sorted(bagian),
            "pose": "netral",
            "frame_size": list(frame.size),
            "sha256_rgba": digest,
            "deterministic": frame.tobytes() == ulang.tobytes(),
            "rendered_against_background": frame.tobytes() != latar.tobytes(),
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
