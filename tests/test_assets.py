from pathlib import Path
import json

import pytest

from video2d.assets import AssetError, AssetRegistry, anchor_asset_for_instance, instance_world_matrix
from video2d.scene import Scene
from video2d.titik_kait import resolve_anchor


def _project(tmp_path: Path, *, asset_id="meja"):
    (tmp_path / "meja.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="50"></svg>',
        encoding="utf-8",
    )
    sidecar = {
        "asset_id": asset_id,
        "geometry": {
            "width": 100, "height": 50,
            "origin": {"x": 0, "y": 0},
            "pivot": {"x": 50, "y": 25},
        },
        "anchors": [{
            "id": "permukaan-atas", "position": {"x": 50, "y": 5},
            "orientation": 0, "tags": ["contact", "support"],
            "compatibility": ["support"], "radius": 20,
            "max_connections": 4,
        }],
    }
    (tmp_path / "meja.svg.anchors.json").write_text(
        json.dumps(sidecar), encoding="utf-8"
    )
    return {"assets": [{"id": asset_id, "type": "vector", "source": "meja.svg"}]}


def test_registry_resolves_ids_to_files_inside_project(tmp_path: Path):
    (tmp_path / "latar.webp").write_bytes(b"contoh")
    registry = AssetRegistry.from_project({
        "assets": [{"id": "latar", "type": "raster", "source": "latar.webp"}],
    }, tmp_path)
    assert registry.ids == ("latar",)
    assert registry.get("latar").path == (tmp_path / "latar.webp").resolve()
    assert registry.resolve("latar").is_file()


def test_registry_rejects_missing_asset(tmp_path: Path):
    with pytest.raises(AssetError, match="tidak ditemukan"):
        AssetRegistry.from_project({
            "assets": [{"id": "hilang", "type": "raster", "source": "tidak-ada.webp"}],
        }, tmp_path)


def test_registry_rejects_path_traversal(tmp_path: Path):
    with pytest.raises(AssetError, match="traversal"):
        AssetRegistry.from_project({
            "assets": [{"id": "keluar", "type": "raster", "source": "../rahasia.png"}],
        }, tmp_path)


def test_registry_rejects_symlink_outside_project(tmp_path: Path):
    outside = tmp_path.parent / "aset-luar.png"
    outside.write_bytes(b"contoh")
    (tmp_path / "tautan.png").symlink_to(outside)
    with pytest.raises(AssetError, match="keluar dari root"):
        AssetRegistry.from_project({
            "assets": [{"id": "tautan", "type": "raster", "source": "tautan.png"}],
        }, tmp_path)


def test_registry_rejects_unknown_asset_id(tmp_path: Path):
    registry = AssetRegistry.from_project({"assets": []}, tmp_path)
    with pytest.raises(AssetError, match="tidak ditemukan"):
        registry.get("tidak_ada")


def test_registry_loads_sidecar_metadata_without_changing_project_schema(tmp_path):
    project = _project(tmp_path)
    registry = AssetRegistry.from_project(project, tmp_path)
    record = registry.get("meja")
    assert record.geometry.width == 100
    assert record.geometry.pivot_x == 50
    assert record.anchors[0].id == "permukaan-atas"
    assert record.anchors[0].compatibility == ("support",)


def test_registry_rejects_duplicate_anchor_ids(tmp_path):
    project = _project(tmp_path)
    sidecar = tmp_path / "meja.svg.anchors.json"
    data = json.loads(sidecar.read_text())
    data["anchors"].append(data["anchors"][0])
    sidecar.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="duplikat"):
        AssetRegistry.from_project(project, tmp_path)


def test_registry_rejects_anchor_outside_geometry(tmp_path):
    project = _project(tmp_path)
    sidecar = tmp_path / "meja.svg.anchors.json"
    data = json.loads(sidecar.read_text())
    data["anchors"][0]["position"]["x"] = 101
    sidecar.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="di luar bounds"):
        AssetRegistry.from_project(project, tmp_path)


def test_registry_rejects_sidecar_for_different_asset_id(tmp_path):
    project = _project(tmp_path, asset_id="meja")
    sidecar = tmp_path / "meja.svg.anchors.json"
    data = json.loads(sidecar.read_text())
    data["asset_id"] = "kursi"
    sidecar.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="asset_id"):
        AssetRegistry.from_project(project, tmp_path)


def test_scene_instance_resolves_asset_anchors_in_world_coordinates(tmp_path):
    project = _project(tmp_path)
    registry = AssetRegistry.from_project(project, tmp_path)
    scene = Scene.from_dict({
        "id": "uji", "duration_frames": 1,
        "instances": [{
            "id": "meja-instance", "asset": "meja", "layer": 0,
            "transform": {"x": 300, "y": 200, "scale_x": 2,
                          "scale_y": 3, "rotation_deg": 90},
        }],
    })
    instance = scene.instances[0]
    anchor_asset = anchor_asset_for_instance(registry.get(instance.asset_id), instance)
    anchor = resolve_anchor(anchor_asset, "permukaan-atas")
    assert (anchor.x, anchor.y) == pytest.approx((360, 200))


def test_same_asset_can_create_independent_instances(tmp_path):
    project = _project(tmp_path)
    registry = AssetRegistry.from_project(project, tmp_path)
    scene = Scene.from_dict({
        "id": "uji", "duration_frames": 1,
        "instances": [
            {"id": "meja-a", "asset": "meja", "layer": 0,
             "transform": {"x": 100, "y": 100}},
            {"id": "meja-b", "asset": "meja", "layer": 1,
             "transform": {"x": 300, "y": 200, "scale_x": 2}},
        ],
    })
    first, second = [
        resolve_anchor(anchor_asset_for_instance(registry.get(item.asset_id), item),
                       "permukaan-atas")
        for item in scene.instances
    ]
    assert (first.x, first.y) != (second.x, second.y)
    assert first.asset_id == "meja-a"
    assert second.asset_id == "meja-b"


def test_registry_rejects_external_asset_pivot_without_explicit_permission(tmp_path):
    project = _project(tmp_path)
    sidecar = tmp_path / "meja.svg.anchors.json"
    data = json.loads(sidecar.read_text())
    data["geometry"]["pivot"] = {"x": 120, "y": 25}
    sidecar.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="allow_external_pivot dan alasan"):
        AssetRegistry.from_project(project, tmp_path)


def test_registry_accepts_external_asset_pivot_with_reason(tmp_path):
    project = _project(tmp_path)
    sidecar = tmp_path / "meja.svg.anchors.json"
    data = json.loads(sidecar.read_text())
    data["geometry"]["pivot"] = {"x": 120, "y": 25}
    data["geometry"]["allow_external_pivot"] = True
    data["geometry"]["external_pivot_reason"] = "Poros mekanis berada di luar bidang visual aset."
    sidecar.write_text(json.dumps(data))
    registry = AssetRegistry.from_project(project, tmp_path)
    assert registry.get("meja").geometry.allow_external_pivot is True
    assert registry.get("meja").geometry.external_pivot_reason


def test_registry_rejects_external_pivot_permission_without_reason(tmp_path):
    project = _project(tmp_path)
    sidecar = tmp_path / "meja.svg.anchors.json"
    data = json.loads(sidecar.read_text())
    data["geometry"]["allow_external_pivot"] = True
    sidecar.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="wajib memiliki alasan"):
        AssetRegistry.from_project(project, tmp_path)


def test_registry_rejects_string_for_external_pivot_permission(tmp_path):
    project = _project(tmp_path)
    sidecar = tmp_path / "meja.svg.anchors.json"
    data = json.loads(sidecar.read_text())
    data["geometry"]["allow_external_pivot"] = "false"
    sidecar.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="harus berupa boolean"):
        AssetRegistry.from_project(project, tmp_path)


def test_registry_rejects_non_text_external_pivot_reason(tmp_path):
    project = _project(tmp_path)
    sidecar = tmp_path / "meja.svg.anchors.json"
    data = json.loads(sidecar.read_text())
    data["geometry"]["external_pivot_reason"] = 123
    sidecar.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="harus berupa teks"):
        AssetRegistry.from_project(project, tmp_path)


def test_renderer_matrix_rejects_sidecar_dimensions_different_from_image(tmp_path):
    project = _project(tmp_path)
    registry = AssetRegistry.from_project(project, tmp_path)
    scene = Scene.from_dict({
        "id": "uji-ukuran", "duration_frames": 1,
        "instances": [{
            "id": "meja-instance", "asset": "meja", "layer": 0,
            "transform": {"x": 100, "y": 100},
        }],
    })
    with pytest.raises(AssetError, match="tidak cocok dengan citra"):
        instance_world_matrix(
            registry.get("meja"), scene.instances[0], image_size=(200, 50)
        )


def test_renderer_matrix_rejects_invalid_image_size(tmp_path):
    project = _project(tmp_path)
    registry = AssetRegistry.from_project(project, tmp_path)
    scene = Scene.from_dict({
        "id": "uji-ukuran", "duration_frames": 1,
        "instances": [{
            "id": "meja-instance", "asset": "meja", "layer": 0,
            "transform": {"x": 100, "y": 100},
        }],
    })
    with pytest.raises(AssetError, match="Ukuran citra"):
        instance_world_matrix(
            registry.get("meja"), scene.instances[0], image_size=(0, 50)
        )
