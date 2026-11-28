import math

import pytest

from video2d.characters.anchors import (
    AnchorError,
    resolve_body_anchors,
    transform_point,
)
from video2d.characters.kinematics import KinematicsError, pose_delta_for_limb, solve_two_bone
from video2d.characters.model import CharacterDefinition
from video2d.characters.rig import CharacterRig


def test_two_bone_solver_reaches_target_and_preserves_segment_lengths():
    result = solve_two_bone((0, 0), (6, 0), 5, 5, bend_direction=1)

    assert result.reachable is True
    assert result.target == pytest.approx((6, 0))
    assert math.dist(result.root, result.joint) == pytest.approx(5)
    assert math.dist(result.joint, result.target) == pytest.approx(5)
    assert result.joint[1] > 0


def test_two_bone_solver_supports_opposite_elbow_or_knee_direction():
    left = solve_two_bone((0, 0), (6, 0), 5, 5, bend_direction=1)
    right = solve_two_bone((0, 0), (6, 0), 5, 5, bend_direction=-1)

    assert left.joint[1] == pytest.approx(-right.joint[1])
    assert left.joint[0] == pytest.approx(right.joint[0])


def test_two_bone_solver_uses_pole_to_choose_the_joint_side():
    result = solve_two_bone((0, 0), (6, 0), 5, 5, pole=(0, -10))

    assert result.joint[1] < 0


def test_two_bone_solver_clamps_target_that_is_too_close():
    result = solve_two_bone((0, 0), (0.1, 0), 6, 4)

    assert result.reachable is False
    assert math.dist(result.root, result.target) == pytest.approx(2.5, abs=1e-6)


def test_two_bone_solver_clamps_unreachable_target_without_nan():
    result = solve_two_bone((2, 3), (40, 3), 5, 4)

    assert result.reachable is False
    assert math.dist(result.root, result.target) == pytest.approx(8.5, abs=1e-6)
    assert math.isfinite(result.upper_angle)
    assert math.isfinite(result.lower_angle)


def test_two_bone_solver_rejects_invalid_lengths_and_coordinates():
    with pytest.raises(KinematicsError, match="positif"):
        solve_two_bone((0, 0), (2, 2), 0, 4)
    with pytest.raises(KinematicsError, match="finite"):
        solve_two_bone((0, float("nan")), (2, 2), 4, 4)
    with pytest.raises(KinematicsError, match="dua koordinat"):
        solve_two_bone(None, (2, 2), 4, 4)


def test_transform_point_applies_affine_rotation_and_translation():
    assert transform_point((0, 1, -1, 0, 10, 20), (2, 0)) == pytest.approx((10, 22))


def _rig():
    definition = CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": "humanoid-uji",
        "root_node": "torso",
        "nodes": [
            {
                "id": "torso", "x": 10, "y": 20, "rotation_deg": 90,
                "geometry": {
                    "width": 100, "height": 100,
                    "anchors": {"body": {"x": 4, "y": 5}},
                },
            },
            {
                "id": "hand", "parent": "torso", "x": 8, "y": 0,
                "geometry": {
                    "width": 20, "height": 20,
                    "anchors": {"palm": {"x": 2, "y": 0}},
                },
            },
            {
                "id": "hand-kanan", "parent": "torso", "x": -8, "y": 0,
                "geometry": {
                    "width": 20, "height": 20,
                    "anchors": {"palm": {"x": 2, "y": 0}},
                },
            },
            {
                "id": "foot", "parent": "torso", "x": 0, "y": 30,
                "geometry": {
                    "width": 20, "height": 20,
                    "anchors": {"sole": {"x": 3, "y": 2}},
                },
            },
            {
                "id": "foot-kanan", "parent": "torso", "x": 0, "y": 40,
                "geometry": {
                    "width": 20, "height": 20,
                    "anchors": {"sole": {"x": 3, "y": 2}},
                },
            },
        ],
    })
    return CharacterRig(definition)


def test_body_anchor_contract_resolves_local_anchors_after_parent_transform():
    rig = _rig()
    mapping = {
        "hand_left": ("hand", "palm"),
        "hand_right": ("hand-kanan", "palm"),
        "foot_left": ("foot", "sole"),
        "foot_right": ("foot-kanan", "sole"),
        "body_center": ("torso", "body"),
    }

    anchors = resolve_body_anchors(rig, mapping)

    assert anchors["hand_left"] == pytest.approx((10, 30))
    assert anchors["foot_left"] == pytest.approx((-22, 23))
    assert anchors["body_center"] == pytest.approx((5, 24))
    assert anchors["hand_right"] == pytest.approx((10, 14))
    assert anchors["foot_right"] == pytest.approx((-32, 23))


def test_body_anchor_contract_keeps_legacy_aliases_optional():
    anchors = resolve_body_anchors(
        _rig(),
        {"hand_left": ("hand", "palm")},
    )

    assert anchors["hand_left"] == pytest.approx((10, 30))



def test_ik_solution_converts_to_local_pose_that_reaches_target_through_elbow_joint():
    nodes = [
        {"id": "bahu"},
        {"id": "lengan-atas", "parent": "bahu"},
        {"id": "siku", "parent": "lengan-atas", "x": 5},
        {"id": "lengan-bawah", "parent": "siku"},
        {"id": "ujung-tangan", "parent": "lengan-bawah", "x": 5},
    ]
    rig = CharacterRig(CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": "lengan-uji",
        "root_node": "bahu",
        "nodes": nodes,
    }))
    solution = solve_two_bone((0, 0), (6, 0), 5, 5)
    delta = pose_delta_for_limb(rig, "lengan-atas", "lengan-bawah", solution)
    pose_data = {
        node_id: {"rotation_deg": transform.rotation_deg}
        for node_id, transform in delta.items()
    }
    rig_with_pose = CharacterRig(CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": "lengan-uji",
        "root_node": "bahu",
        "nodes": nodes,
        "poses": {"jangkau": pose_data},
    }))

    endpoint = next(
        node for node in rig_with_pose.evaluate("jangkau")
        if node.id == "ujung-tangan"
    )
    assert (endpoint.world_matrix[4], endpoint.world_matrix[5]) == pytest.approx(
        solution.target, abs=1e-7
    )



def test_body_anchor_contract_rejects_duplicate_anchor_references():
    mapping = {
        "hand_left": ("hand", "palm"),
        "hand_right": ("hand", "palm"),
        "foot_left": ("foot", "sole"),
        "foot_right": ("foot-kanan", "sole"),
        "body_center": ("torso", "body"),
    }

    with pytest.raises(AnchorError, match="unik"):
        resolve_body_anchors(_rig(), mapping)
