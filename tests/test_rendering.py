from pathlib import Path

from PIL import Image
import pytest

from video2d.rendering import render_scene


def _project(root: Path, assets: list[dict]) -> dict:
    return {
        "project": {"width": 64, "height": 64, "fps": 24, "background": "#ffffff"},
        "assets": assets,
    }


def test_render_scene_composites_svg_and_raster_in_layer_order(tmp_path: Path):
    (tmp_path / "lingkaran.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20">'
        '<circle cx="10" cy="10" r="10" fill="#ff0000"/></svg>',
        encoding="utf-8",
    )
    Image.new("RGBA", (10, 10), (0, 0, 255, 255)).save(tmp_path / "kotak.png")
    project = _project(tmp_path, [
        {"id": "vektor", "type": "vector", "source": "lingkaran.svg"},
        {"id": "raster", "type": "raster", "source": "kotak.png"},
    ])
    scene = {
        "id": "adegan", "duration_frames": 1,
        "instances": [
            {"id": "atas", "asset": "raster", "layer": 2, "transform": {"x": 20, "y": 20}},
            {"id": "bawah", "asset": "vektor", "layer": 1, "transform": {"x": 20, "y": 20}},
        ],
    }

    frame = render_scene(project, scene, tmp_path)

    assert frame.size == (64, 64)
    assert frame.getpixel((20, 20)) == (0, 0, 255, 255)
    assert frame.getpixel((14, 14)) == (255, 0, 0, 255)


def test_render_scene_applies_opacity_and_is_deterministic(tmp_path: Path):
    Image.new("RGBA", (8, 8), (0, 0, 0, 255)).save(tmp_path / "hitam.png")
    project = _project(tmp_path, [{"id": "hitam", "type": "raster", "source": "hitam.png"}])
    scene = {"id": "adegan", "duration_frames": 1, "instances": [{
        "id": "objek", "asset": "hitam", "layer": 0,
        "transform": {"x": 8, "y": 8, "opacity": 0.5},
    }]}

    first = render_scene(project, scene, tmp_path)
    second = render_scene(project, scene, tmp_path)

    assert first.tobytes() == second.tobytes()
    pixel = first.getpixel((8, 8))
    # Skia melakukan kuantisasi alpha 8-bit; toleransi satu tingkat kanal
    # diperlukan untuk hasil komposisi setengah transparan lintas versi backend.
    assert pixel[:3] in {(126, 126, 126), (127, 127, 127)}
    assert pixel[3] == 255


def test_render_scene_renders_rig_parts_and_named_pose(tmp_path: Path):
    Image.new("RGBA", (12, 12), (255, 0, 0, 255)).save(tmp_path / "badan.png")
    Image.new("RGBA", (6, 6), (0, 0, 255, 255)).save(tmp_path / "tangan.png")
    (tmp_path / "karakter.json").write_text(
        """{
          "character_format_version": "1.0.0",
          "id": "tokoh", "root_node": "badan",
          "nodes": [
            {"id": "badan", "asset": "badan", "x": 0, "y": 0,\n             "geometry": {"width": 12, "height": 12}},
            {"id": "tangan", "parent": "badan", "asset": "tangan", "x": 12, "y": 0,\n             "geometry": {"width": 6, "height": 6}}
          ],
          "poses": {
            "angkat": {"tangan": {"x": 0, "y": 12, "rotation_deg": 0}}
          }
        }""",
        encoding="utf-8",
    )
    project = _project(tmp_path, [
        {"id": "badan", "type": "raster", "source": "badan.png"},
        {"id": "tangan", "type": "raster", "source": "tangan.png"},
        {"id": "tokoh", "type": "rig", "source": "karakter.json"},
    ])
    scene = {"id": "adegan", "duration_frames": 1, "instances": [{
        "id": "pemeran", "asset": "tokoh", "layer": 0,
        "transform": {"x": 10, "y": 10},
    }]}

    base = render_scene(project, scene, tmp_path)
    raised = render_scene(project, scene, tmp_path, character_poses={"pemeran": "angkat"})

    assert base.getpixel((15, 15)) == (255, 0, 0, 255)
    assert base.getpixel((24, 12)) == (0, 0, 255, 255)
    assert raised.getpixel((24, 12)) == (255, 255, 255, 255)
    assert raised.getpixel((24, 24)) == (0, 0, 255, 255)
    assert base.tobytes() != raised.tobytes()


def test_render_scene_rejects_invalid_rig_reference(tmp_path: Path):
    (tmp_path / "karakter.json").write_text(
        '{"character_format_version":"1.0.0","id":"tokoh","root_node":"badan",'
        '"nodes":[{"id":"badan","asset":"hilang"}]}',
        encoding="utf-8",
    )
    project = _project(tmp_path, [{"id": "tokoh", "type": "rig", "source": "karakter.json"}])
    scene = {"id": "adegan", "duration_frames": 1, "instances": [{
        "id": "pemeran", "asset": "tokoh", "layer": 0,
    }]}

    try:
        render_scene(project, scene, tmp_path)
    except ValueError as error:
        assert "tidak ditemukan" in str(error)
    else:
        raise AssertionError("Referensi aset rig yang hilang harus ditolak")


def test_same_character_definition_can_be_reused_across_scenes(tmp_path: Path):
    Image.new("RGBA", (8, 8), (20, 80, 160, 255)).save(tmp_path / "badan.png")
    (tmp_path / "karakter.json").write_text(
        '{"character_format_version":"1.0.0","id":"tokoh","root_node":"badan",'
        '"nodes":[{"id":"badan","asset":"badan","geometry":{"width":8,"height":8}}],"poses":{}}',
        encoding="utf-8",
    )
    project = _project(tmp_path, [
        {"id": "badan", "type": "raster", "source": "badan.png"},
        {"id": "tokoh", "type": "rig", "source": "karakter.json"},
    ])
    scene_1 = {"id": "adegan-1", "duration_frames": 1, "instances": [{
        "id": "pemeran-a", "asset": "tokoh", "layer": 0, "transform": {"x": 5, "y": 6},
    }]}
    scene_2 = {"id": "adegan-2", "duration_frames": 1, "instances": [{
        "id": "pemeran-b", "asset": "tokoh", "layer": 0, "transform": {"x": 30, "y": 28},
    }]}

    frame_1 = render_scene(project, scene_1, tmp_path)
    frame_2 = render_scene(project, scene_2, tmp_path)

    # Ambil sampel bagian dalam raster, bukan piksel batas tepat pada origin.
    assert frame_1.getpixel((8, 9)) == (20, 80, 160, 255)
    assert frame_2.getpixel((33, 31)) == (20, 80, 160, 255)
    assert frame_1.tobytes() != frame_2.tobytes()


def test_render_scene_applies_alpha_mask_without_mutating_source(tmp_path: Path):
    import video2d.effects as effects

    Image.new("RGBA", (8, 8), (220, 40, 30, 255)).save(tmp_path / "objek.png")
    mask = Image.new("RGBA", (8, 8), (255, 255, 255, 0))
    for x in range(4):
        for y in range(8):
            mask.putpixel((x, y), (255, 255, 255, 255))
    mask.save(tmp_path / "mask.png")
    project = _project(tmp_path, [
        {"id": "objek", "type": "raster", "source": "objek.png"},
        {"id": "mask", "type": "raster", "source": "mask.png"},
    ])
    scene = {"id": "adegan", "duration_frames": 1, "instances": [{
        "id": "target", "asset": "objek", "layer": 0,
        "transform": {"x": 8, "y": 8},
    }]}
    definition = effects.EffectsDefinition.from_dict({
        "id": "potong", "mask": {"asset": "mask", "mode": "alpha"},
    })
    instance = effects.EffectsInstance.from_dict({
        "id": "terapan", "effects": "potong", "target": "target",
    })

    frame = render_scene(project, scene, tmp_path, effects=((definition, instance),))

    assert frame.getpixel((5, 8)) == (220, 40, 30, 255)
    assert frame.getpixel((10, 8)) == (255, 255, 255, 255)


def test_render_scene_renders_shadow_from_source_silhouette(tmp_path: Path):
    import video2d.effects as effects

    Image.new("RGBA", (8, 8), (220, 40, 30, 255)).save(tmp_path / "objek.png")
    project = _project(tmp_path, [
        {"id": "objek", "type": "raster", "source": "objek.png"},
    ])
    scene = {"id": "adegan", "duration_frames": 1, "instances": [{
        "id": "target", "asset": "objek", "layer": 0,
        "transform": {"x": 8, "y": 8},
    }]}
    definition = effects.EffectsDefinition.from_dict({
        "id": "bayang", "shadow": {
            "offset_x": 5, "offset_y": 0, "blur_radius": 0,
            "color": "#000000", "opacity": 1,
        },
    })
    instance = effects.EffectsInstance.from_dict({
        "id": "terapan", "effects": "bayang", "target": "target",
    })

    frame = render_scene(project, scene, tmp_path, effects=((definition, instance),))

    assert frame.getpixel((14, 8)) == (0, 0, 0, 255)
    assert frame.getpixel((6, 8)) == (220, 40, 30, 255)


def test_render_scene_draws_particles_deterministically_from_absolute_frame(tmp_path: Path):
    from video2d.particles import ParticleEmitter

    project = _project(tmp_path, [])
    scene = {"id": "partikel", "duration_frames": 40, "instances": []}
    emitter = ParticleEmitter.from_dict({
        "id": "debu", "seed": 123, "count": 30,
        "x": 32, "y": 32,
        "velocity_x_min": -1, "velocity_x_max": 1,
        "velocity_y_min": -1, "velocity_y_max": 1,
        "lifetime_frames": 40, "radius": 2, "color": "#ff0000",
    })

    first = render_scene(
        project, scene, tmp_path, particle_emitters=(emitter,), particle_frame=12,
    )
    render_scene(
        project, scene, tmp_path, particle_emitters=(emitter,), particle_frame=3,
    )
    repeated = render_scene(
        project, scene, tmp_path, particle_emitters=(emitter,), particle_frame=12,
    )
    next_frame = render_scene(
        project, scene, tmp_path, particle_emitters=(emitter,), particle_frame=13,
    )

    assert first.tobytes() == repeated.tobytes()
    assert first.tobytes() != next_frame.tobytes()


def test_render_scene_requires_explicit_particle_frame(tmp_path: Path):
    from video2d.particles import ParticleEmitter
    from video2d.rendering import RenderError

    emitter = ParticleEmitter.from_dict({
        "id": "debu", "seed": 1, "count": 1, "lifetime_frames": 10,
    })
    with pytest.raises(RenderError, match="particle_frame wajib"):
        render_scene(
            _project(tmp_path, []),
            {"id": "partikel", "duration_frames": 10, "instances": []},
            tmp_path,
            particle_emitters=(emitter,),
        )


def test_render_scene_applies_camera_without_mutating_world_transform(tmp_path: Path):
    from video2d.camera import Camera
    from video2d.scene import Scene

    Image.new("RGBA", (8, 8), (220, 30, 40, 255)).save(tmp_path / "objek.png")
    project = _project(tmp_path, [{"id": "objek", "type": "raster", "source": "objek.png"}])
    scene_data = {"id": "adegan", "duration_frames": 1, "instances": [{
        "id": "target", "asset": "objek", "layer": 0,
        "transform": {"x": 32, "y": 32},
    }]}
    before = Scene.from_dict(scene_data).instances[0].transform
    normal = render_scene(project, scene_data, tmp_path)
    diperbesar = render_scene(
        project, scene_data, tmp_path, camera=Camera(32, 32, 2),
    )
    after = Scene.from_dict(scene_data).instances[0].transform

    assert before == after
    assert normal.getpixel((38, 32)) == (255, 255, 255, 255)
    assert diperbesar.getpixel((38, 32)) == (220, 30, 40, 255)
