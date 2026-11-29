from PIL import Image
import pytest

from video2d.assets import AssetRegistry
from video2d.environment import (
    EnvironmentDefinition,
    EnvironmentError,
    EnvironmentInstance,
    environment_scene_instances,
    environment_world_surfaces,
)
from video2d.rendering import render_scene


def _registry(tmp_path):
    Image.new("RGBA", (8, 8), (10, 20, 30, 255)).save(tmp_path / "latar.png")
    Image.new("RGBA", (4, 4), (200, 100, 50, 255)).save(tmp_path / "depan.png")
    return AssetRegistry.from_project({"assets": [
        {"id": "latar", "type": "raster", "source": "latar.png"},
        {"id": "depan", "type": "raster", "source": "depan.png"},
    ]}, tmp_path)


def test_environment_definition_can_be_instanced_independently(tmp_path):
    registry = _registry(tmp_path)
    definition = EnvironmentDefinition.from_dict({
        "id": "hutan",
        "planes": [
            {"id": "jauh", "asset": "latar", "layer": -10},
            {"id": "dekat", "asset": "depan", "layer": 10,
             "transform": {"x": 12, "y": 6, "opacity": 0.5}},
        ],
    })
    first = EnvironmentInstance.from_dict({"id": "hutan-a", "environment": "hutan", "x": 5})
    second = EnvironmentInstance.from_dict({"id": "hutan-b", "environment": "hutan", "x": 30})
    a = environment_scene_instances(definition, first, registry)
    b = environment_scene_instances(definition, second, registry)

    assert [item.id for item in a] == ["hutan-a.jauh", "hutan-a.dekat"]
    assert a[1].transform.x == 17
    assert a[1].transform.opacity == 0.5
    assert b[1].transform.x == 42
    assert definition.planes[1].transform.x == 12


def test_environment_rejects_duplicate_plane_ids():
    with pytest.raises(EnvironmentError, match="duplikat"):
        EnvironmentDefinition.from_dict({
            "id": "kabut",
            "planes": [
                {"id": "bidang", "asset": "a", "layer": 0},
                {"id": "bidang", "asset": "b", "layer": 1},
            ],
        })


def test_environment_rejects_non_finite_placement():
    with pytest.raises(EnvironmentError, match="finite"):
        EnvironmentInstance.from_dict({
            "id": "kabut-a", "environment": "kabut", "x": float("nan")
        })


def test_environment_rejects_missing_asset(tmp_path):
    registry = AssetRegistry.from_project({"assets": []}, tmp_path)
    definition = EnvironmentDefinition.from_dict({
        "id": "kabut", "planes": [{"id": "depan", "asset": "hilang", "layer": 0}]
    })
    instance = EnvironmentInstance.from_dict({"id": "kabut-a", "environment": "kabut"})
    with pytest.raises(EnvironmentError, match="tidak terdaftar"):
        environment_scene_instances(definition, instance, registry)


def test_environment_planes_render_through_scene_and_skia(tmp_path):
    registry = _registry(tmp_path)
    definition = EnvironmentDefinition.from_dict({
        "id": "lapisan",
        "planes": [
            {"id": "belakang", "asset": "latar", "layer": -2},
            {"id": "depan", "asset": "depan", "layer": 2, "transform": {"x": 2, "y": 2}},
        ],
    })
    instances = environment_scene_instances(
        definition,
        EnvironmentInstance.from_dict({"id": "lingkungan", "environment": "lapisan"}),
        registry,
    )
    project = {
        "project": {"width": 32, "height": 32, "fps": 24, "background": "#ffffff"},
        "assets": [
            {"id": "latar", "type": "raster", "source": "latar.png"},
            {"id": "depan", "type": "raster", "source": "depan.png"},
        ],
    }
    scene = {"id": "uji", "duration_frames": 1, "instances": []}
    frame = render_scene(
        project, scene, tmp_path,
        environments=((definition, EnvironmentInstance.from_dict({
            "id": "lingkungan", "environment": "lapisan", "x": 8, "y": 8
        })),),
    )
    # Anchor pusat memetakan pusat bidang ke posisi x/y; lingkungan digeser
    # agar bidang latar dan bidang depan sama-sama tampak pada kanvas.
    assert frame.getpixel((11, 11)) == (200, 100, 50, 255)
    assert frame.getpixel((5, 5)) == (10, 20, 30, 255)



def test_environment_depth_factor_controls_camera_translation_only(tmp_path):
    Image.new("RGBA", (8, 8), (20, 180, 80, 255)).save(tmp_path / "lapis.png")
    project = {
        "project": {"width": 64, "height": 64, "fps": 24, "background": "#ffffff"},
        "assets": [{"id": "lapis", "type": "raster", "source": "lapis.png"}],
    }
    definition = EnvironmentDefinition.from_dict({
        "id": "berlapis",
        "planes": [{"id": "jauh", "asset": "lapis", "layer": 0, "depth_factor": 0.5}],
    })
    instance = EnvironmentInstance.from_dict({
        "id": "latar", "environment": "berlapis", "x": 32, "y": 32,
    })
    scene = {"id": "uji", "duration_frames": 1, "instances": []}
    registry = AssetRegistry.from_project(project, tmp_path)
    before = environment_scene_instances(definition, instance, registry)[0].transform

    from video2d.camera import Camera
    from video2d.rendering import render_scene
    frame = render_scene(
        project, scene, tmp_path, environments=((definition, instance),),
        camera=Camera(40, 32, 1),
    )

    after = environment_scene_instances(definition, instance, registry)[0].transform
    assert before == after
    assert frame.getpixel((28, 32)) == (20, 180, 80, 255)
    assert frame.getpixel((32, 32)) == (255, 255, 255, 255)


def test_environment_rejects_invalid_depth_factor():
    with pytest.raises(EnvironmentError, match="Faktor kedalaman"):
        EnvironmentDefinition.from_dict({
            "id": "rusak",
            "planes": [{"id": "jauh", "asset": "a", "layer": 0, "depth_factor": 1.5}],
        })


def test_environment_surfaces_follow_the_exact_plane_instance_transform(tmp_path):
    registry = _registry(tmp_path)
    definition = EnvironmentDefinition.from_dict({
        "id": "panggung",
        "planes": [{
            "id": "tanah",
            "asset": "latar",
            "layer": 0,
            "transform": {
                "x": 10, "y": 20, "scale_x": 2, "scale_y": 1,
                "rotation_deg": 0,
            },
            "surfaces": [{
                "id": "pijakan",
                "start": {"x": 0, "y": 7},
                "end": {"x": 8, "y": 7},
            }],
        }],
    })
    instance = EnvironmentInstance.from_dict({
        "id": "panggung-a", "environment": "panggung", "x": 5, "y": 3,
    })

    surfaces = environment_world_surfaces(definition, instance, registry)

    assert len(surfaces) == 1
    assert surfaces[0].id == "panggung-a.tanah.pijakan"
    assert surfaces[0].start == pytest.approx((15, 30))
    assert surfaces[0].end == pytest.approx((31, 30))
    assert surfaces[0].height_at(23) == pytest.approx(30)


def test_environment_rejects_invalid_or_duplicate_surface_definitions():
    with pytest.raises(EnvironmentError, match="tidak valid"):
        EnvironmentDefinition.from_dict({
            "id": "rusak",
            "planes": [{
                "id": "tanah", "asset": "latar", "layer": 0,
                "surfaces": [{
                    "id": "nol",
                    "start": {"x": 1, "y": 1},
                    "end": {"x": 1, "y": 1},
                }],
            }],
        })

    with pytest.raises(EnvironmentError, match="duplikat"):
        EnvironmentDefinition.from_dict({
            "id": "duplikat",
            "planes": [{
                "id": "tanah", "asset": "latar", "layer": 0,
                "surfaces": [
                    {"id": "lantai", "start": {"x": 0, "y": 1}, "end": {"x": 8, "y": 1}},
                    {"id": "lantai", "start": {"x": 0, "y": 2}, "end": {"x": 8, "y": 2}},
                ],
            }],
        })
