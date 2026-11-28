"""Pembuktian kontrak CharacterRig untuk geometri stickman dan humanoid."""
import math

from video2d.characters import CharacterDefinition, CharacterRig, pose_delta_for_limb, solve_two_bone


def _fixture(gaya: str) -> CharacterRig:
    if gaya == "stickman":
        nodes = [
            {"id": "akar"},
            {"id": "bahu", "parent": "akar"},
            {"id": "lengan-atas", "parent": "bahu"},
            {"id": "siku", "parent": "lengan-atas", "x": 30},
            {"id": "lengan-bawah", "parent": "siku"},
            {"id": "telapak", "parent": "lengan-bawah", "x": 30},
            {"id": "pinggul", "parent": "akar", "y": 10},
            {"id": "paha", "parent": "pinggul"},
            {"id": "lutut", "parent": "paha", "y": 34},
            {"id": "betis", "parent": "lutut"},
            {"id": "telapak-kaki", "parent": "betis", "y": 34},
        ]
        poses = {
            "netral": {},
            "dekat-wajah": {"lengan-atas": {"rotation_deg": -70},
                            "lengan-bawah": {"rotation_deg": -45}},
            "duduk": {"paha": {"rotation_deg": -90},
                      "betis": {"rotation_deg": 90}},
        }
    else:
        nodes = [
            {"id": "torso"},
            {"id": "bahu", "parent": "torso", "x": 8, "y": 18},
            {"id": "lengan-atas", "parent": "bahu"},
            {"id": "siku", "parent": "lengan-atas", "x": 48},
            {"id": "lengan-bawah", "parent": "siku"},
            {"id": "telapak", "parent": "lengan-bawah", "x": 42},
            {"id": "pinggul", "parent": "torso", "x": 20, "y": 90},
            {"id": "paha", "parent": "pinggul"},
            {"id": "lutut", "parent": "paha", "y": 52},
            {"id": "betis", "parent": "lutut"},
            {"id": "telapak-kaki", "parent": "betis", "y": 48},
        ]
        poses = {
            "netral": {},
            "dekat-wajah": {"lengan-atas": {"rotation_deg": -85},
                            "lengan-bawah": {"rotation_deg": -55}},
            "duduk": {"paha": {"rotation_deg": -90},
                      "betis": {"rotation_deg": 90}},
            "condong": {"torso": {"rotation_deg": -12},
                        "lengan-atas": {"rotation_deg": 25}},
        }
    return CharacterRig(CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": f"fixture-{gaya}",
        "root_node": nodes[0]["id"],
        "nodes": nodes,
        "poses": poses,
    }))


def test_one_character_rig_contract_accepts_stickman_and_humanoid_shapes():
    for gaya in ("stickman", "humanoid"):
        rig = _fixture(gaya)
        assert isinstance(rig, CharacterRig)
        assert {node.id for node in rig.evaluate()} == {
            item.id for item in rig.definition.nodes
        }
        for pose in rig.definition.poses:
            hasil = rig.evaluate(pose.id)
            assert all(math.isfinite(value) for node in hasil
                       for value in node.world_matrix)


def test_proportion_changes_do_not_require_a_different_ik_solver():
    panjang = {"stickman": (30.0, 30.0), "humanoid": (48.0, 42.0)}
    for gaya, (atas, bawah) in panjang.items():
        rig = _fixture(gaya)
        target = (atas + bawah - 4.0, -8.0)
        solusi = solve_two_bone((0.0, 0.0), target, atas, bawah)
        delta = pose_delta_for_limb(
            rig, "lengan-atas", "lengan-bawah", solusi
        )
        assert set(delta) == {"lengan-atas", "lengan-bawah"}
        assert all(math.isfinite(p.rotation_deg) for p in delta.values())


def test_evaluation_is_deterministic_and_does_not_mutate_definition():
    rig = _fixture("humanoid")
    sebelum = rig.definition
    pertama = rig.evaluate("duduk")
    kedua = rig.evaluate("duduk")
    assert pertama == kedua
    assert rig.definition is sebelum
