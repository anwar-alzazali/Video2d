import math

import pytest

from video2d.characters import (
    CharacterDefinition,
    CharacterRig,
    KinematicsError,
    solve_two_bone,
)


@pytest.mark.parametrize("pole", [(100.0, 0.0), (0.0, 100.0), (-100.0, 0.0)])
def test_ik_target_berimpit_root_tetap_mengarahkan_siku_ke_sisi_pole(pole):
    result = solve_two_bone(
        (0.0, 0.0), (0.0, 0.0), 10.0, 10.0, pole=pole
    )

    assert not result.reachable
    assert all(math.isfinite(value) for value in (
        *result.root, *result.joint, *result.target,
        result.upper_angle, result.lower_angle,
    ))
    arah_ke_pole = (
        result.joint[0] * pole[0] + result.joint[1] * pole[1]
    )
    assert arah_ke_pole > 0


def test_ik_pole_tepat_di_root_memakai_fallback_bend_direction():
    result = solve_two_bone(
        (0.0, 0.0), (0.0, 0.0), 10.0, 8.0,
        pole=(0.0, 0.0), bend_direction=-1,
    )
    assert all(math.isfinite(value) for value in (
        *result.joint, *result.target, result.upper_angle, result.lower_angle
    ))


def test_ik_menolak_pole_non_finite_meski_target_berimpit_root():
    with pytest.raises(KinematicsError, match="finite"):
        solve_two_bone(
            (0.0, 0.0), (0.0, 0.0), 10.0, 8.0,
            pole=(float("nan"), 1.0),
        )


def test_rig_menolak_node_visual_tanpa_bounds_geometri():
    definition = CharacterDefinition.from_dict({
        "id": "rig-bounds",
        "root_node": "badan",
        "nodes": [{"id": "badan", "asset": "badan"}],
    })
    rig = CharacterRig(definition)

    class Registry:
        def get(self, asset_id):
            class Record:
                id = asset_id
                type = "raster"
                geometry = None
            return Record()

    from video2d.characters import CharacterError
    with pytest.raises(CharacterError, match="geometry.width"):
        rig.validate_assets(Registry())


@pytest.mark.parametrize("size", [(100, 50), (99, 50), (100, 51), (0, 50)])
def test_rig_memvalidasi_bounds_node_dengan_ukuran_citra_aktual(size):
    definition = CharacterDefinition.from_dict({
        "id": "rig-bounds",
        "root_node": "badan",
        "nodes": [{
            "id": "badan", "asset": "badan",
            "geometry": {"width": 100, "height": 50},
        }],
    })
    rig = CharacterRig(definition)
    node = rig.definition.nodes[0]
    if size == (100, 50):
        rig.validate_asset_dimensions(node, *size)
    else:
        from video2d.characters import CharacterError
        with pytest.raises(CharacterError):
            rig.validate_asset_dimensions(node, *size)


def test_pose_delta_ik_menolak_parent_dengan_skala_non_uniform():
    from video2d.characters import pose_delta_for_limb

    rig = CharacterRig(CharacterDefinition.from_dict({
        "id": "rig-skala-non-uniform",
        "root_node": "root",
        "nodes": [
            {"id": "root", "scale_x": 2.0, "scale_y": 1.0},
            {"id": "upper", "parent": "root", "x": 10.0},
            {"id": "lower", "parent": "upper", "x": 10.0},
        ],
    }))
    solution = solve_two_bone((0.0, 0.0), (12.0, 8.0), 10.0, 10.0)

    with pytest.raises(KinematicsError, match="skala seragam"):
        pose_delta_for_limb(rig, "upper", "lower", solution)


def test_pose_delta_ik_menerima_parent_dengan_skala_seragam():
    from video2d.characters import pose_delta_for_limb

    rig = CharacterRig(CharacterDefinition.from_dict({
        "id": "rig-skala-seragam",
        "root_node": "root",
        "nodes": [
            {"id": "root", "scale_x": 2.0, "scale_y": 2.0},
            {"id": "upper", "parent": "root", "x": 10.0},
            {"id": "lower", "parent": "upper", "x": 10.0},
        ],
    }))
    solution = solve_two_bone((0.0, 0.0), (12.0, 8.0), 10.0, 10.0)
    delta = pose_delta_for_limb(rig, "upper", "lower", solution)

    assert set(delta) == {"upper", "lower"}
    assert all(math.isfinite(item.rotation_deg) for item in delta.values())
