from copy import deepcopy

from video2d.validation import validate_project


PROJECT_VALID = {
    "version": "1.0.0",
    "project": {
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "background": "#20242B"
    },
    "assets": [
        {"id": "latar_utama", "type": "raster", "source": "assets/backgrounds/latar.webp"},
        {"id": "tokoh_utama", "type": "rig", "source": "assets/characters/tokoh/rig.json"}
    ],
    "scenes": [
        {
            "id": "adegan_001",
            "duration_frames": 150,
            "instances": [
                {
                    "id": "latar_instance",
                    "asset": "latar_utama",
                    "layer": 0,
                    "transform": {"x": 0, "y": 0, "scale_x": 1, "scale_y": 1}
                },
                {
                    "id": "tokoh_instance",
                    "asset": "tokoh_utama",
                    "layer": 10,
                    "transform": {"x": 540, "y": 1200, "opacity": 1}
                }
            ]
        }
    ]
}


def test_spesifikasi_valid_diterima():
    assert validate_project(PROJECT_VALID) == []


def test_versi_tidak_dikenal_ditolak():
    project = deepcopy(PROJECT_VALID)
    project["version"] = "2.0.0"
    assert any("version" in error for error in validate_project(project))


def test_referensi_aset_hilang_ditolak():
    project = deepcopy(PROJECT_VALID)
    project["scenes"][0]["instances"][0]["asset"] = "aset_tidak_ada"
    assert any("tidak ditemukan" in error for error in validate_project(project))


def test_id_aset_ganda_ditolak():
    project = deepcopy(PROJECT_VALID)
    project["assets"].append(deepcopy(project["assets"][0]))
    assert any("ID aset" in error for error in validate_project(project))


def test_path_traversal_ditolak():
    project = deepcopy(PROJECT_VALID)
    project["assets"][0]["source"] = "../../rahasia.png"
    assert any("traversal" in error for error in validate_project(project))


def test_opacity_di_luar_rentang_ditolak():
    project = deepcopy(PROJECT_VALID)
    project["scenes"][0]["instances"][0]["transform"]["opacity"] = 1.5
    assert validate_project(project)


def test_properti_tidak_dikenal_ditolak():
    project = deepcopy(PROJECT_VALID)
    project["project"]["renderer_internal"] = "unknown"
    assert validate_project(project)



def test_nan_dan_infinity_ditolak_di_seluruh_proyek():
    for nilai in (float("nan"), float("inf"), float("-inf")):
        project = deepcopy(PROJECT_VALID)
        project["scenes"][0]["instances"][0]["transform"]["x"] = nilai
        errors = validate_project(project)
        assert errors
        assert any("finite" in error for error in errors)


def test_nan_dan_infinity_ditolak_di_metadata_proyek():
    for nilai in (float("nan"), float("inf"), float("-inf")):
        project = deepcopy(PROJECT_VALID)
        project["project"]["custom"] = {"nilai": nilai}
        errors = validate_project(project)
        assert errors
        assert any("finite" in error for error in errors)
