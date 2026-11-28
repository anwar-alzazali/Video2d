from pathlib import Path

from PIL import Image

from video2d.rendering import render_scene


def test_render_scene_composites_svg_and_raster_in_layer_order(tmp_path: Path):
    (tmp_path / "lingkaran.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20">'
        '<circle cx="10" cy="10" r="10" fill="#ff0000"/></svg>',
        encoding="utf-8",
    )
    Image.new("RGBA", (10, 10), (0, 0, 255, 255)).save(tmp_path / "kotak.png")
    project = {
        "project": {"width": 40, "height": 40, "fps": 30, "background": "#ffffff"},
        "assets": [
            {"id": "vektor", "type": "vector", "source": "lingkaran.svg"},
            {"id": "raster", "type": "raster", "source": "kotak.png"},
        ],
    }
    scene = {
        "id": "adegan",
        "duration_frames": 1,
        "instances": [
            {"id": "atas", "asset": "raster", "layer": 2, "transform": {"x": 20, "y": 20}},
            {"id": "bawah", "asset": "vektor", "layer": 1, "transform": {"x": 20, "y": 20}},
        ]
    }

    frame = render_scene(project, scene, tmp_path)

    assert frame.size == (40, 40)
    assert frame.getpixel((20, 20)) == (0, 0, 255, 255)
    assert frame.getpixel((14, 14)) == (255, 0, 0, 255)


def test_render_scene_applies_opacity_and_is_deterministic(tmp_path: Path):
    Image.new("RGBA", (8, 8), (0, 0, 0, 255)).save(tmp_path / "hitam.png")
    project = {
        "project": {"width": 16, "height": 16, "fps": 24, "background": "#ffffff"},
        "assets": [{"id": "hitam", "type": "raster", "source": "hitam.png"}],
    }
    scene = {"id": "adegan", "duration_frames": 1, "instances": [{
        "id": "objek", "asset": "hitam", "layer": 0,
        "transform": {"x": 8, "y": 8, "opacity": 0.5},
    }]}

    first = render_scene(project, scene, tmp_path)
    second = render_scene(project, scene, tmp_path)

    assert first.tobytes() == second.tobytes()
    assert first.getpixel((8, 8)) == (127, 127, 127, 255)


def test_render_scene_rejects_rig_asset_for_now(tmp_path: Path):
    (tmp_path / "tokoh.json").write_text("{}", encoding="utf-8")
    project = {
        "project": {"width": 8, "height": 8, "fps": 24},
        "assets": [{"id": "tokoh", "type": "rig", "source": "tokoh.json"}],
    }
    scene = {"id": "adegan", "duration_frames": 1, "instances": [{"id": "tokoh-1", "asset": "tokoh", "layer": 0}]}

    try:
        render_scene(project, scene, tmp_path)
    except ValueError as error:
        assert "belum didukung" in str(error)
    else:
        raise AssertionError("Aset rig seharusnya ditolak pada prototipe renderer")
