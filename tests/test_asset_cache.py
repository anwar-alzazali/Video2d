from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from video2d.encoding import FrameSequence
from video2d.rendering import render_scene
from video2d.timeline import ProjectTimeline


def _project(root: Path) -> dict:
    Image.new("RGBA", (4, 4), (220, 30, 40, 255)).save(root / "objek.png")
    return {
        "version": "1.1.0",
        "project": {
            "width": 16,
            "height": 16,
            "fps": 30,
            "background": "#ffffff",
        },
        "assets": [{"id": "objek", "type": "raster", "source": "objek.png"}],
        "scenes": [
            {
                "id": "awal",
                "duration_frames": 2,
                "instances": [{
                    "id": "objek-awal", "asset": "objek", "layer": 0,
                    "transform": {"x": 2, "y": 2},
                }],
            },
            {
                "id": "akhir",
                "duration_frames": 3,
                "instances": [{
                    "id": "objek-akhir", "asset": "objek", "layer": 0,
                    "transform": {"x": 8, "y": 2},
                }],
                "motions": [{
                    "id": "gerak-objek",
                    "duration_frames": 3,
                    "tracks": [{
                        "target_instance": "objek-akhir",
                        "property": "x",
                        "keyframes": [
                            {"frame": 0, "value": 8},
                            {"frame": 2, "value": 12},
                        ],
                    }],
                }],
            },
        ],
    }


def test_cache_mempertahankan_keluaran_pixel_identik(tmp_path: Path, monkeypatch):
    import video2d.rendering.skia_backend as backend

    project = _project(tmp_path)
    dekode = []
    asli = backend._load_asset

    def lacak_dekode(asset, asset_cache=None):
        kunci = (asset.type, str(asset.path))
        if asset_cache is None or kunci not in asset_cache:
            dekode.append(kunci)
        return asli(asset, asset_cache)

    monkeypatch.setattr(backend, "_load_asset", lacak_dekode)
    sequence = FrameSequence.from_project(project, tmp_path)
    hasil_cache = [frame.image.tobytes() for frame in sequence]
    assert len(dekode) == 1

    timeline = ProjectTimeline.from_project(project)
    adegan = {scene["id"]: scene for scene in project["scenes"]}
    hasil_tanpa_cache = []
    for nomor in range(timeline.total_frames):
        posisi = timeline.locate_frame(nomor)
        gambar = render_scene(
            project,
            adegan[posisi.scene_id],
            tmp_path,
            frame=posisi.scene_frame,
            particle_frame=posisi.scene_frame,
        )
        hasil_tanpa_cache.append(gambar.tobytes())

    assert hasil_cache == hasil_tanpa_cache


def test_cache_dilepas_saat_iterasi_ditutup_di_tengah(tmp_path: Path, monkeypatch):
    import video2d.encoding.frame_sequence as modul

    asli = modul.render_scene
    cache_terpakai = []

    def render_dengan_pelacakan(*args, **kwargs):
        cache_terpakai.append(kwargs["asset_cache"])
        return asli(*args, **kwargs)

    monkeypatch.setattr(modul, "render_scene", render_dengan_pelacakan)
    urutan = FrameSequence.from_project(_project(tmp_path), tmp_path).iter_frames()

    next(urutan)
    assert cache_terpakai
    assert len(cache_terpakai[0]) == 1

    urutan.close()
    assert cache_terpakai[0] == {}


def test_cache_dilepas_saat_render_mengalami_error(tmp_path: Path, monkeypatch):
    import video2d.encoding.frame_sequence as modul

    asli = modul.render_scene
    cache_terpakai = []

    def render_gagal(*args, **kwargs):
        cache = kwargs["asset_cache"]
        cache_terpakai.append(cache)
        asli(*args, **kwargs)
        raise RuntimeError("simulasi kegagalan render")

    monkeypatch.setattr(modul, "render_scene", render_gagal)
    urutan = FrameSequence.from_project(_project(tmp_path), tmp_path).iter_frames()

    with pytest.raises(RuntimeError, match="simulasi kegagalan render"):
        next(urutan)

    assert cache_terpakai
    assert cache_terpakai[0] == {}
