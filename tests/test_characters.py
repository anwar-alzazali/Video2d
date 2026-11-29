import pytest

from video2d.assets import AssetError, AssetRegistry
from video2d.characters import CharacterDefinition, CharacterError, CharacterPose, CharacterRig


def _definition(nodes, poses=None):
    return CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": "tokoh-uji",
        "root_node": "badan",
        "nodes": nodes,
        "poses": poses or {},
    })


def test_child_world_transform_inherits_parent_rotation():
    definition = _definition([
        {"id": "badan", "x": 100, "y": 50, "rotation_deg": 90},
        {"id": "lengan", "parent": "badan", "x": 10, "y": 0, "asset": "lengan"},
    ])

    result = {node.id: node for node in CharacterRig(definition).evaluate()}

    assert result["lengan"].world_matrix == pytest.approx(
        (0, 1, -1, 0, 100, 60), abs=1e-9
    )
    assert result["lengan"].asset_id == "lengan"
    assert result["lengan"].depth == 1


def test_pivot_keeps_pivot_position_when_node_rotates():
    definition = _definition([
        {"id": "badan", "x": 40, "y": 25,
         "pivot": {"x": 10, "y": 0}, "rotation_deg": 90},
    ])

    node = CharacterRig(definition).evaluate()[0]

    a, b, c, d, tx, ty = node.world_matrix
    pivot_x = a * 10 + c * 0 + tx
    pivot_y = b * 10 + d * 0 + ty
    assert (pivot_x, pivot_y) == pytest.approx((40, 25), abs=1e-9)


def test_named_pose_applies_delta_without_mutating_definition():
    definition = _definition(
        [
            {"id": "badan"},
            {"id": "kepala", "parent": "badan", "rotation_deg": 5},
        ],
        {"menoleh": {"kepala": {"rotation_deg": 30, "x": 2}}},
    )
    rig = CharacterRig(definition)

    base = {node.id: node for node in rig.evaluate()}
    posed = {node.id: node for node in rig.evaluate("menoleh")}

    assert base["kepala"].world_matrix != posed["kepala"].world_matrix
    assert definition.nodes[1].rotation_deg == 5
    assert rig.evaluate() == rig.evaluate()


def test_unknown_parent_is_rejected():
    definition = _definition([
        {"id": "badan"},
        {"id": "kepala", "parent": "hilang"},
    ])

    with pytest.raises(CharacterError, match="tidak ditemukan"):
        CharacterRig(definition)


def test_cycle_is_rejected():
    definition = _definition([
        {"id": "badan"},
        {"id": "lengan", "parent": "kepala"},
        {"id": "kepala", "parent": "lengan"},
    ])

    with pytest.raises(CharacterError, match="Siklus"):
        CharacterRig(definition)


def test_duplicate_node_ids_are_rejected():
    definition = _definition([
        {"id": "badan"},
        {"id": "badan", "parent": "badan"},
    ])

    with pytest.raises(CharacterError, match="duplikat"):
        CharacterRig(definition)


def test_pose_cannot_reference_unknown_node():
    definition = _definition(
        [{"id": "badan"}],
        {"rusak": {"tangan": {"rotation_deg": 20}}},
    )

    with pytest.raises(CharacterError, match="tidak dikenal"):
        CharacterRig(definition)


def test_unknown_pose_is_rejected():
    rig = CharacterRig(_definition([{"id": "badan"}]))

    with pytest.raises(CharacterError, match="Pose tidak ditemukan"):
        rig.evaluate("tidak-ada")


def test_validate_assets_accepts_registered_visual_assets(tmp_path):
    (tmp_path / "kepala.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="48"></svg>', encoding="utf-8")
    registry = AssetRegistry.from_project({
        "assets": [{"id": "kepala", "type": "vector", "source": "kepala.svg"}]
    }, tmp_path)
    rig = CharacterRig(_definition([
        {"id": "badan"},
        {"id": "kepala", "parent": "badan", "asset": "kepala",
         "geometry": {"width": 32, "height": 48}},
    ]))

    rig.validate_assets(registry)


def test_validate_assets_rejects_missing_asset(tmp_path):
    registry = AssetRegistry.from_project({"assets": []}, tmp_path)
    rig = CharacterRig(_definition([
        {"id": "badan", "asset": "hilang"},
    ]))

    with pytest.raises(AssetError, match="tidak ditemukan"):
        rig.validate_assets(registry)


def test_validate_assets_rejects_non_visual_asset_type(tmp_path):
    (tmp_path / "tokoh.json").write_text("{}", encoding="utf-8")
    registry = AssetRegistry.from_project({
        "assets": [{"id": "rig-lain", "type": "rig", "source": "tokoh.json"}]
    }, tmp_path)
    rig = CharacterRig(_definition([
        {"id": "badan", "asset": "rig-lain"},
    ]))

    with pytest.raises(CharacterError, match="harus bertipe vector atau raster"):
        rig.validate_assets(registry)


def test_non_finite_transform_is_rejected():
    definition = _definition([{"id": "badan", "x": float("nan")}])

    with pytest.raises(CharacterError, match="finite"):
        CharacterRig(definition)


def test_render_order_is_global_and_independent_of_hierarchy_depth():
    definition = _definition([
        {"id": "badan", "draw_order": 0},
        {"id": "lengan", "parent": "badan", "draw_order": 0},
        {"id": "tangan", "parent": "lengan", "draw_order": 0},
        {"id": "kaki", "parent": "badan", "draw_order": 1},
    ])

    result = CharacterRig(definition).evaluate()

    assert [node.id for node in result] == ["badan", "lengan", "tangan", "kaki"]


def test_child_world_transform_inherits_non_uniform_parent_scale():
    definition = _definition([
        {"id": "badan", "scale_x": 2, "scale_y": 3},
        {"id": "lengan", "parent": "badan", "x": 4, "y": 5},
    ])

    result = {node.id: node for node in CharacterRig(definition).evaluate()}

    assert result["lengan"].world_matrix == pytest.approx(
        (2, 0, 0, 3, 8, 15), abs=1e-9
    )


def test_pose_scale_is_composed_with_base_node_scale():
    definition = _definition(
        [{"id": "badan", "scale_x": 2, "scale_y": 3}],
        {"membesar": {"badan": {"scale_x": 1.5, "scale_y": 2}}},
    )

    base = CharacterRig(definition).evaluate()[0]
    posed = CharacterRig(definition).evaluate("membesar")[0]

    assert base.world_matrix[:4] == pytest.approx((2, 0, 0, 3), abs=1e-9)
    assert posed.world_matrix[:4] == pytest.approx((3, 0, 0, 6), abs=1e-9)


def test_geometry_anchor_and_pivot_are_validated_at_rig_load():
    definition = _definition([
        {"id": "badan", "asset": "badan",
         "geometry": {"width": 40, "height": 60,
                      "anchors": {"bahu": {"x": 5, "y": 12},
                                  "pinggang": {"x": 20, "y": 58}}},
         "pivot": {"x": 20, "y": 30}},
    ])
    CharacterRig(definition)


@pytest.mark.parametrize("anchor", [
    {"x": None, "y": 2},
    {"x": float("nan"), "y": 2},
    {"x": 41, "y": 2},
])
def test_invalid_anchor_is_rejected_while_loading_rig_definition(anchor):
    # Seluruh proses pemuatan harus berada dalam cakupan penangkap exception.
    with pytest.raises(CharacterError, match="Anchor 'keluar'.*lengan"):
        definition = _definition([
            {"id": "badan"},
            {"id": "lengan", "parent": "badan", "geometry": {
                "width": 40, "height": 60, "anchors": {"keluar": anchor}
            }},
        ])
        CharacterRig(definition)


def test_incomplete_geometry_bounds_are_rejected():
    definition = _definition([
        {"id": "badan", "geometry": {"width": 40, "anchors": {}}},
    ])
    with pytest.raises(CharacterError, match="width dan height"):
        CharacterRig(definition)


def test_external_pivot_requires_explicit_reason():
    definition = _definition([
        {"id": "badan", "pivot": {"x": 50, "y": 30},
         "geometry": {"width": 40, "height": 60, "anchors": {}}},
    ])
    with pytest.raises(CharacterError, match="allow_external_pivot"):
        CharacterRig(definition)


def test_anchor_connection_must_coincide_in_world_space():
    definition = _definition([
        {"id": "badan", "geometry": {
            "width": 20, "height": 20,
            "anchors": {"keluar": {"x": 10, "y": 10}},
        }},
        {"id": "lengan", "parent": "badan", "x": 10, "y": 10,
         "pivot": {"x": 2, "y": 2}, "geometry": {
             "width": 12, "height": 6,
             "anchors": {"masuk": {"x": 2, "y": 2}},
         }},
    ])
    definition = CharacterDefinition(
        id=definition.id, root_node=definition.root_node,
        nodes=definition.nodes, poses=definition.poses,
        connections=(("badan", "keluar", "lengan", "masuk"),),
    )

    rig = CharacterRig(definition)
    assert {node.id for node in rig.evaluate()} == {"badan", "lengan"}


def test_anchor_connection_rejects_world_space_gap():
    definition = _definition([
        {"id": "badan", "geometry": {
            "width": 20, "height": 20,
            "anchors": {"keluar": {"x": 10, "y": 10}},
        }},
        {"id": "lengan", "parent": "badan", "x": 9, "y": 8,
         "pivot": {"x": 2, "y": 2}, "geometry": {
             "width": 12, "height": 6,
             "anchors": {"masuk": {"x": 2, "y": 2}},
         }},
    ])
    definition = CharacterDefinition(
        id=definition.id, root_node=definition.root_node,
        nodes=definition.nodes, poses=definition.poses,
        connections=(("badan", "keluar", "lengan", "masuk"),),
    )

    with pytest.raises(CharacterError, match="Sambungan anchor terputus"):
        CharacterRig(definition).evaluate()


def test_anchor_connection_rejects_unknown_anchor():
    definition = _definition([
        {"id": "badan", "geometry": {"width": 20, "height": 20,
          "anchors": {"keluar": {"x": 10, "y": 10}}}},
        {"id": "lengan", "parent": "badan", "geometry": {
          "width": 12, "height": 6, "anchors": {"masuk": {"x": 0, "y": 0}}}},
    ])
    definition = CharacterDefinition(
        id=definition.id, root_node=definition.root_node,
        nodes=definition.nodes, poses=definition.poses,
        connections=(("badan", "hilang", "lengan", "masuk"),),
    )

    with pytest.raises(CharacterError, match="Anchor sambungan tidak ditemukan"):
        CharacterRig(definition)


def test_anchor_connection_remains_closed_after_child_rotation():
    base = _definition([
        {"id": "badan", "geometry": {
            "width": 20, "height": 20,
            "anchors": {"keluar": {"x": 10, "y": 10}},
        }},
        {"id": "lengan", "parent": "badan", "x": 10, "y": 10,
         "pivot": {"x": 2, "y": 2}, "geometry": {
             "width": 12, "height": 6,
             "anchors": {"masuk": {"x": 2, "y": 2}},
         }},
    ])
    definition = CharacterDefinition(
        id=base.id, root_node=base.root_node, nodes=base.nodes,
        poses=(CharacterPose.from_dict("tekuk", {"lengan": {"rotation_deg": 135}}),),
        connections=(("badan", "keluar", "lengan", "masuk"),),
    )

    CharacterRig(definition).evaluate("tekuk")


def test_anchor_connections_are_loaded_from_character_definition():
    definition = CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": "tokoh-sambung",
        "root_node": "badan",
        "nodes": [
            {"id": "badan", "geometry": {"width": 20, "height": 20,
             "anchors": {"bahu": {"x": 10, "y": 5}}}},
            {"id": "lengan", "parent": "badan", "x": 8, "y": 3,
             "geometry": {"width": 12, "height": 8,
             "anchors": {"pangkal": {"x": 2, "y": 2}}}},
        ],
        "connections": [{
            "parent_node": "badan", "parent_anchor": "bahu",
            "child_node": "lengan", "child_anchor": "pangkal",
        }],
    })

    assert len(definition.connections) == 1
    CharacterRig(definition).evaluate()


def test_anchor_connection_requires_direct_parent_child_relationship():
    definition = _definition([
        {"id": "badan", "geometry": {"width": 20, "height": 20,
         "anchors": {"keluar": {"x": 10, "y": 10}}}},
        {"id": "bahu", "parent": "badan", "geometry": {"width": 4, "height": 4,
         "anchors": {"keluar": {"x": 2, "y": 2}}}},
        {"id": "lengan", "parent": "bahu", "geometry": {"width": 12, "height": 6,
         "anchors": {"masuk": {"x": 2, "y": 2}}}},
    ])
    definition = CharacterDefinition(
        id=definition.id, root_node=definition.root_node, nodes=definition.nodes,
        connections=(("badan", "keluar", "lengan", "masuk"),),
    )

    with pytest.raises(CharacterError, match="child langsung"):
        CharacterRig(definition)

def test_global_render_order_uses_declaration_order_not_depth_first_walk():
    definition = _definition([
        {"id": "badan", "render_order": 0},
        {"id": "cabang-a", "parent": "badan", "render_order": 0},
        {"id": "cabang-b", "parent": "badan", "render_order": 0},
        {"id": "daun-a", "parent": "cabang-a", "render_order": 0},
    ])

    result = CharacterRig(definition).evaluate()

    assert [node.id for node in result] == [
        "badan", "cabang-a", "cabang-b", "daun-a"
    ]


def test_anchor_node_wajib_memiliki_bounds_geometri():
    definition = _definition([
        {"id": "badan", "geometry": {"anchors": {"pusat": {"x": 0, "y": 0}}}},
    ])
    with pytest.raises(CharacterError, match="wajib memiliki bounds geometri"):
        CharacterRig(definition)


def test_anchor_non_finite_ditolak():
    definition = _definition([
        {"id": "badan", "geometry": {
            "width": 10, "height": 10,
            "anchors": {"pusat": {"x": float("nan"), "y": 0}},
        }},
    ])
    with pytest.raises(CharacterError, match="tidak finite"):
        CharacterRig(definition)



@pytest.mark.parametrize("value", ["false", 0, 1])
def test_external_pivot_permission_must_be_boolean(value):
    with pytest.raises(CharacterError, match="harus berupa boolean"):
        _definition([{
            "id": "badan", "allow_external_pivot": value,
            "external_pivot_reason": "poros di luar bidang",
            "geometry": {"width": 20, "height": 20, "anchors": {}},
        }])


def test_external_pivot_reason_must_be_text():
    with pytest.raises(CharacterError, match="harus berupa teks"):
        _definition([{
            "id": "badan", "allow_external_pivot": True,
            "external_pivot_reason": 123,
            "geometry": {"width": 20, "height": 20, "anchors": {}},
        }])


def test_node_motion_delta_diterapkan_tanpa_memutasi_definisi_rig():
    from video2d.characters import PoseTransform

    definition = _definition([
        {"id": "badan"},
        {"id": "lengan", "parent": "badan", "x": 10, "y": 0},
    ], {"netral": {"lengan": {"rotation_deg": 5}}})
    rig = CharacterRig(definition)
    base = {item.id: item for item in rig.evaluate("netral")}
    moved = {item.id: item for item in rig.evaluate(
        "netral", {"lengan": PoseTransform(x=2, rotation_deg=20)}
    )}
    assert base["lengan"].world_matrix != moved["lengan"].world_matrix
    assert definition.poses[0].transforms[0][1].rotation_deg == 5
    assert rig.evaluate("netral") == rig.evaluate("netral")
