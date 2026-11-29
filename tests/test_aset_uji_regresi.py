import hashlib
import json
import os
from pathlib import Path

from video2d.assets import AssetRegistry, anchor_asset_for_instance
from video2d.rendering import render_scene
from video2d.scene import Scene
from video2d.titik_kait import (
    AnchorConstraint,
    AnchorInteraction,
    AnchorLink,
    validate_interaction,
)


def test_render_scene_regresi_aset_sumber_dan_kontak_karakter_bangku():
    """Jalur sidecar -> registry -> instance -> render memakai aset CC0 asli."""
    root = Path(__file__).parent / "fixtures"
    asset_root = root.parent.parent / "aset_uji"
    project_root = root / "proyek-aset-uji"

    # Sumber fixture dibaca langsung dari folder aset yang disalin apa adanya.
    project = {
        "project": {
            "width": 280,
            "height": 360,
            "fps": 24,
            "background": "#ffffff",
        },
        "assets": [
            {"id": "badan", "type": "vector", "source": "karakter/badan.svg"},
            {"id": "kepala", "type": "vector", "source": "karakter/kepala.svg"},
            {"id": "lengan-atas", "type": "vector", "source": "karakter/lengan-atas.svg"},
            {"id": "lengan-bawah", "type": "vector", "source": "karakter/lengan-bawah.svg"},
            {"id": "paha", "type": "vector", "source": "karakter/paha.svg"},
            {"id": "betis", "type": "vector", "source": "karakter/betis.svg"},
            {"id": "bangku", "type": "vector", "source": "properti/bangku.svg"},
        ],
    }
    scene_data = {
        "id": "kontak-karakter-bangku",
        "duration_frames": 1,
        "instances": [
            {"id": "bangku-01", "asset": "bangku", "layer": 0,
             "transform": {"x": 130, "y": 165}},
            {"id": "badan-01", "asset": "badan", "layer": 1,
             "transform": {"x": 130, "y": 75}},
            {"id": "kepala-01", "asset": "kepala", "layer": 2,
             "transform": {"x": 130, "y": 75}},
            {"id": "lengan-atas-kiri", "asset": "lengan-atas", "layer": 3,
             "transform": {"x": 90, "y": 75}},
            {"id": "lengan-atas-kanan", "asset": "lengan-atas", "layer": 3,
             "transform": {"x": 170, "y": 75}},
            {"id": "lengan-bawah-kiri", "asset": "lengan-bawah", "layer": 4,
             "transform": {"x": 90, "y": 121}},
            {"id": "lengan-bawah-kanan", "asset": "lengan-bawah", "layer": 4,
             "transform": {"x": 170, "y": 121}},
            {"id": "paha-kiri", "asset": "paha", "layer": 5,
             "transform": {"x": 110, "y": 165}},
            {"id": "paha-kanan", "asset": "paha", "layer": 5,
             "transform": {"x": 150, "y": 165}},
            {"id": "betis-kiri", "asset": "betis", "layer": 6,
             "transform": {"x": 110, "y": 227}},
            {"id": "betis-kanan", "asset": "betis", "layer": 6,
             "transform": {"x": 150, "y": 227}},
        ],
    }

    # Project root menunjuk tepat pada folder aset yang disediakan.
    project_root = asset_root
    registry = AssetRegistry.from_project(project, project_root)
    scene = Scene.from_dict(scene_data)
    by_id = {instance.id: instance for instance in scene.instances}

    badan = anchor_asset_for_instance(
        registry.get("badan"), by_id["badan-01"]
    )
    bangku = anchor_asset_for_instance(
        registry.get("bangku"), by_id["bangku-01"]
    )
    pairs = validate_interaction(
        AnchorInteraction("duduk-di-bangku", (
            AnchorLink(
                "badan-01", "panggul",
                "bangku-01", "permukaan-duduk",
                AnchorConstraint(position_tolerance=0.01),
            ),
        )),
        {"badan-01": badan, "bangku-01": bangku},
    )
    assert len(pairs) == 1
    assert (pairs[0][0].x, pairs[0][0].y) == (pairs[0][1].x, pairs[0][1].y)

    frame = render_scene(project, scene_data, project_root)
    frame_ulang = render_scene(project, scene_data, project_root)

    # Simpan frame Skia bila CI meminta bukti visual; pengujian lokal tetap
    # tidak membuat artefak di luar direktori sementara.
    lokasi_bukti = os.environ.get("VIDEO2D_FIXTURE_OUTPUT")
    if lokasi_bukti:
        path_bukti = Path(lokasi_bukti)
        path_bukti.parent.mkdir(parents=True, exist_ok=True)
        frame.save(path_bukti, format="PNG")
        path_bukti.with_suffix(".json").write_text(
            json.dumps({
                "backend": "video2d.rendering.render_scene (Skia)",
                "scene": scene_data["id"],
                "fixture": "aset_uji_video2d.zip",
                "frame_size": list(frame.size),
                "sha256_rgba": hashlib.sha256(frame.tobytes()).hexdigest(),
                "deterministic": frame.tobytes() == frame_ulang.tobytes(),
            }, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    assert frame.size == (280, 360)
    # Bagian bawah sepatu harus tetap berada di dalam kanvas, tidak terpotong.
    assert frame.getpixel((110, 300)) == (90, 58, 34, 255)
    assert frame.tobytes() == frame_ulang.tobytes()
    assert frame.getpixel((130, 100)) == (47, 111, 179, 255)
    assert frame.getpixel((76, 165)) == (169, 118, 63, 255)
    assert frame.getpixel((184, 165)) == (169, 118, 63, 255)
    assert hashlib.sha256(frame.tobytes()).hexdigest() == hashlib.sha256(
        frame_ulang.tobytes()
    ).hexdigest()
