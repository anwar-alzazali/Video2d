from pathlib import Path

import pytest

from video2d.assets import AssetError, AssetRegistry


def test_registry_resolves_ids_to_files_inside_project(tmp_path: Path):
    (tmp_path / "latar.webp").write_bytes(b"contoh")
    project = {
        "assets": [
            {"id": "latar", "type": "raster", "source": "latar.webp"},
        ]
    }

    registry = AssetRegistry.from_project(project, tmp_path)

    assert registry.ids == ("latar",)
    assert registry.get("latar").path == (tmp_path / "latar.webp").resolve()
    assert registry.resolve("latar").is_file()


def test_registry_rejects_missing_asset(tmp_path: Path):
    project = {
        "assets": [
            {"id": "hilang", "type": "raster", "source": "tidak-ada.webp"},
        ]
    }

    with pytest.raises(AssetError, match="tidak ditemukan"):
        AssetRegistry.from_project(project, tmp_path)


def test_registry_rejects_path_traversal(tmp_path: Path):
    project = {
        "assets": [
            {"id": "keluar", "type": "raster", "source": "../rahasia.png"},
        ]
    }

    with pytest.raises(AssetError, match="traversal"):
        AssetRegistry.from_project(project, tmp_path)


def test_registry_rejects_symlink_outside_project(tmp_path: Path):
    outside = tmp_path.parent / "aset-luar.png"
    outside.write_bytes(b"contoh")
    (tmp_path / "tautan.png").symlink_to(outside)
    project = {
        "assets": [
            {"id": "tautan", "type": "raster", "source": "tautan.png"},
        ]
    }

    with pytest.raises(AssetError, match="keluar dari root"):
        AssetRegistry.from_project(project, tmp_path)


def test_registry_rejects_unknown_asset_id(tmp_path: Path):
    registry = AssetRegistry.from_project({"assets": []}, tmp_path)

    with pytest.raises(AssetError, match="tidak ditemukan"):
        registry.get("tidak_ada")
