from pathlib import Path

from PIL import Image

from video2d.motion import Motion, MotionEvaluator
from video2d.rendering import render_scene
from video2d.validation import validate_project


def test_kontrak_1_0_menolak_motion_dan_1_1_menerimanya():
    project = {
        "version": "1.0.0",
        "project": {"width": 64, "height": 64, "fps": 24},
        "assets": [{"id": "bola", "type": "raster", "source": "bola.png"}],
        "scenes": [{
            "id": "adegan", "duration_frames": 20,
            "instances": [{"id": "bola-1", "asset": "bola", "layer": 0}],
            "motions": [{
                "id": "gerak", "duration_frames": 12,
                "tracks": [{"target_instance": "bola-1", "property": "x",
                            "keyframes": [{"frame": 0, "value": 0}]}],
            }],
        }],
    }
    assert any("1.1.0" in item for item in validate_project(project))
    project["version"] = "1.1.0"
    assert validate_project(project) == []


def test_render_skia_mengonsumsi_motion_frame_dan_mengulang_deterministik(tmp_path: Path):
    Image.new("RGBA", (8, 8), (20, 40, 200, 255)).save(tmp_path / "bola.png")
    project = {
        "version": "1.1.0",
        "project": {"width": 64, "height": 64, "fps": 24, "background": "#ffffff"},
        "assets": [{"id": "bola", "type": "raster", "source": "bola.png"}],
    }
    scene = {
        "id": "adegan", "duration_frames": 12,
        "instances": [{"id": "bola-1", "asset": "bola", "layer": 0,
                       "transform": {"x": 4, "y": 8}}],
        "motions": [{
            "id": "bola-bergerak", "duration_frames": 12,
            "tracks": [
                {"target_instance": "bola-1", "property": "x",
                 "keyframes": [{"frame": 0, "value": 4},
                               {"frame": 6, "value": 28},
                               {"frame": 11, "value": 48}]},
                {"target_instance": "bola-1", "property": "rotation_deg",
                 "keyframes": [{"frame": 0, "value": 0},
                               {"frame": 11, "value": 90}]},
                {"target_instance": "bola-1", "property": "opacity",
                 "keyframes": [{"frame": 0, "value": 1},
                               {"frame": 11, "value": 0.5}]},
            ],
        }],
    }
    awal = render_scene(project, scene, tmp_path, frame=0)
    tengah = render_scene(project, scene, tmp_path, frame=6)
    akhir = render_scene(project, scene, tmp_path, frame=11)
    ulang = render_scene(project, scene, tmp_path, frame=6)
    setelah_selesai = render_scene(project, scene, tmp_path, frame=12)
    assert awal.tobytes() != tengah.tobytes()
    assert tengah.tobytes() != akhir.tobytes()
    assert tengah.tobytes() == ulang.tobytes()
    # Setelah durasi gerak habis, properti dilepas kembali ke transformasi dasar.
    assert setelah_selesai.tobytes() == awal.tobytes()


def test_motion_node_rig_mengubah_transformasi_anggota_tubuh(tmp_path: Path):
    Image.new("RGBA", (12, 12), (220, 20, 20, 255)).save(tmp_path / "badan.png")
    Image.new("RGBA", (6, 6), (20, 20, 220, 255)).save(tmp_path / "lengan.png")
    (tmp_path / "rig.json").write_text(
        '{"character_format_version":"1.0.0","id":"tokoh","root_node":"badan",'
        '"nodes":[{"id":"badan","asset":"badan","geometry":{"width":12,"height":12}},'
        '{"id":"lengan","parent":"badan","asset":"lengan","x":12,"y":0,'
        '"geometry":{"width":6,"height":6}}],"poses":{}}',
        encoding="utf-8",
    )
    project = {
        "project": {"width": 64, "height": 64, "fps": 24, "background": "#ffffff"},
        "assets": [
            {"id": "badan", "type": "raster", "source": "badan.png"},
            {"id": "lengan", "type": "raster", "source": "lengan.png"},
            {"id": "tokoh", "type": "rig", "source": "rig.json"},
        ],
    }
    scene = {
        "id": "adegan", "duration_frames": 11,
        "instances": [{"id": "pemeran", "asset": "tokoh", "layer": 0,
                       "transform": {"x": 10, "y": 10}}],
        "motions": [{
            "id": "gerak-lengan", "duration_frames": 11,
            "tracks": [{
                "target_instance": "pemeran", "target_node": "lengan",
                "property": "rotation_deg",
                "keyframes": [{"frame": 0, "value": 0},
                              {"frame": 10, "value": 90}],
            }],
        }],
    }
    frame_awal = render_scene(project, scene, tmp_path, frame=0)
    frame_akhir = render_scene(project, scene, tmp_path, frame=10)
    assert frame_awal.tobytes() != frame_akhir.tobytes()


def test_validator_menolak_target_instance_hilang_dan_durasi_berlebih():
    project = {
        "version": "1.1.0",
        "project": {"width": 64, "height": 64, "fps": 24},
        "assets": [{"id": "bola", "type": "raster", "source": "bola.png"}],
        "scenes": [{
            "id": "adegan", "duration_frames": 5,
            "instances": [{"id": "bola-1", "asset": "bola", "layer": 0}],
            "motions": [{
                "id": "gerak", "duration_frames": 6,
                "tracks": [{"target_instance": "tidak-ada", "property": "x",
                            "keyframes": [{"frame": 0, "value": 0}]}],
            }],
        }],
    }
    errors = validate_project(project)
    assert any("melebihi durasi adegan" in item for item in errors)
    assert any("tidak ditemukan" in item for item in errors)
