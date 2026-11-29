import json

import pytest

from video2d.assets import AssetRegistry, anchor_asset_for_instance
from video2d.scene import Scene

from video2d.characters import CharacterDefinition, CharacterRig
from video2d.titik_kait import (
    AnchorAsset,
    AnchorConstraint,
    AnchorDefinition,
    AnchorInteraction,
    AnchorLink,
    UniversalAnchorError,
    align_anchor_assets,
    anchor_asset_from_rig,
    resolve_anchor,
    validate_interaction,
)


def _anchor(anchor_id, x, y, *, orientation=None, tags=("contact",),
            compatibility=("contact",), capacity=None, radius=0):
    return AnchorDefinition(
        id=anchor_id, x=x, y=y, orientation_deg=orientation,
        tags=tags, compatibility=compatibility,
        max_connections=capacity, radius=radius,
    )


def test_anchor_uses_free_ids_and_shared_contract_for_any_asset_kind():
    character = AnchorAsset("personagem", (_anchor("telapak-kanan", 12, 24),))
    prop = AnchorAsset("cangkir", (_anchor("gagang-01", 4, 8),))
    environment = AnchorAsset("meja", (_anchor("permukaan-atas", 40, 0, radius=20),))

    assert resolve_anchor(character, "telapak-kanan").x == 12
    assert resolve_anchor(prop, "gagang-01").y == 8
    assert resolve_anchor(environment, "permukaan-atas").radius == 20


def test_anchor_world_transform_applies_translation_rotation_and_scale():
    asset = AnchorAsset(
        "aset",
        (_anchor("kait", 4, 5, orientation=0),),
        world_matrix=(0, 2, -3, 0, 100, 50),
    )

    resolved = resolve_anchor(asset, "kait")

    assert (resolved.x, resolved.y) == pytest.approx((85, 58))
    assert resolved.orientation_deg == pytest.approx(90)


def test_duplicate_anchor_ids_and_non_finite_values_are_rejected():
    with pytest.raises(UniversalAnchorError, match="duplikat"):
        AnchorAsset("aset", (_anchor("sama", 0, 0), _anchor("sama", 1, 1)))
    with pytest.raises(UniversalAnchorError, match="finite"):
        AnchorAsset("aset", (_anchor("rusak", float("nan"), 0),))


def test_missing_anchor_is_rejected():
    asset = AnchorAsset("aset", (_anchor("ada", 0, 0),))
    with pytest.raises(UniversalAnchorError, match="tidak ditemukan"):
        resolve_anchor(asset, "hilang")


def test_incompatible_semantic_categories_are_rejected():
    hand = AnchorAsset("karakter", (_anchor("telapak", 0, 0, compatibility=("grip",)),))
    table = AnchorAsset("meja", (_anchor("permukaan", 0, 0, compatibility=("support",)),))
    interaction = AnchorInteraction("sentuh", (
        AnchorLink("karakter", "telapak", "meja", "permukaan"),
    ))

    with pytest.raises(UniversalAnchorError, match="tidak kompatibel"):
        validate_interaction(interaction, {"karakter": hand, "meja": table})


def test_alignment_solves_position_and_orientation_without_asset_type_rules():
    hand = AnchorAsset("karakter", (_anchor("tangan", 5, 5, orientation=0,
                                               compatibility=("grip",)),),
                       world_matrix=(1, 0, 0, 1, 100, 50))
    cup = AnchorAsset("properti", (_anchor("pegangan", 10, 0, orientation=180,
                                              compatibility=("grip",)),),
                      world_matrix=(1, 0, 0, 1, 20, 20))

    aligned = align_anchor_assets(
        hand, "tangan", cup, "pegangan",
        AnchorConstraint(lock_position=True, lock_orientation=True),
    )
    result = resolve_anchor(aligned, "pegangan")
    target = resolve_anchor(hand, "tangan")

    assert (result.x, result.y) == pytest.approx((target.x, target.y))
    assert result.orientation_deg == pytest.approx(target.orientation_deg)


def test_interaction_represents_multiple_anchor_pairs_and_surface_contact():
    person = AnchorAsset("karakter", (
        _anchor("panggul", 10, 10, compatibility=("support",)),
        _anchor("punggung", 12, 4, compatibility=("support",)),
        _anchor("telapak-kaki", 15, 20, compatibility=("support",)),
    ))
    chair = AnchorAsset("kursi", (
        _anchor("dudukan", 10, 10, compatibility=("support",), radius=12),
        _anchor("sandaran", 12, 4, compatibility=("support",)),
    ))
    floor = AnchorAsset("lingkungan", (
        _anchor("bidang-pijakan", 15, 20, compatibility=("support",), radius=100),
    ))
    interaction = AnchorInteraction("duduk", (
        AnchorLink("karakter", "panggul", "kursi", "dudukan"),
        AnchorLink("karakter", "punggung", "kursi", "sandaran"),
        AnchorLink("karakter", "telapak-kaki", "lingkungan", "bidang-pijakan"),
    ))

    pairs = validate_interaction(
        interaction, {"karakter": person, "kursi": chair, "lingkungan": floor}
    )

    assert len(pairs) == 3
    assert pairs[0][0].anchor_id == "panggul"
    assert pairs[2][1].asset_id == "lingkungan"


def test_anchor_capacity_is_enforced_across_interaction_links():
    source = AnchorAsset("sumber", (
        _anchor("satu-satunya", 0, 0, capacity=1),
    ))
    first = AnchorAsset("target-a", (_anchor("a", 0, 0),))
    second = AnchorAsset("target-b", (_anchor("b", 0, 0),))
    interaction = AnchorInteraction("dua-koneksi", (
        AnchorLink("sumber", "satu-satunya", "target-a", "a"),
        AnchorLink("sumber", "satu-satunya", "target-b", "b"),
    ))

    with pytest.raises(UniversalAnchorError, match="Kapasitas"):
        validate_interaction(interaction, {
            "sumber": source, "target-a": first, "target-b": second,
        })


def test_character_rig_anchor_adapts_to_universal_contract_and_scene_transform():
    definition = CharacterDefinition.from_dict({
        "id": "tokoh", "root_node": "badan",
        "nodes": [{
            "id": "badan", "x": 4, "y": 5,
            "geometry": {"width": 20, "height": 20,
                         "anchors": {"telapak": {"x": 2, "y": 3}}},
        }],
    })
    rig = CharacterRig(definition)
    asset = anchor_asset_from_rig(
        rig, "instance-tokoh", "badan",
        instance_matrix=(2, 0, 0, 3, 100, 50),
        metadata={"telapak": _anchor("telapak", 0, 0, compatibility=("grip",))},
    )

    resolved = resolve_anchor(asset, "telapak")

    assert (resolved.x, resolved.y) == pytest.approx((112, 74))
    assert resolved.compatibility == ("grip",)


def test_invalid_affine_matrix_is_rejected():
    with pytest.raises(UniversalAnchorError, match="singular"):
        AnchorAsset("aset", (_anchor("kait", 0, 0),), (1, 0, 2, 0, 0, 0))



def test_area_contact_uses_declared_anchor_radii_when_requested():
    surface = AnchorAsset("lantai", (
        _anchor("bidang", 0, 0, compatibility=("support",), radius=6),
    ))
    foot = AnchorAsset("karakter", (
        _anchor("telapak", 10, 0, compatibility=("support",), radius=5),
    ))
    interaction = AnchorInteraction("pijakan-area", (
        AnchorLink(
            "lantai", "bidang", "karakter", "telapak",
            AnchorConstraint(position_tolerance=0.1, use_contact_radius=True),
        ),
    ))

    assert len(validate_interaction(
        interaction, {"lantai": surface, "karakter": foot}
    )) == 1


def test_orientation_alignment_preserves_target_anchor_position_when_unlocked():
    source = AnchorAsset("sumber", (
        _anchor("a", 0, 0, orientation=90, compatibility=("grip",)),
    ))
    target = AnchorAsset("target", (
        _anchor("b", 10, 0, orientation=0, compatibility=("grip",)),
    ), world_matrix=(1, 0, 0, 1, 20, 30))
    before = resolve_anchor(target, "b")

    aligned = align_anchor_assets(
        source, "a", target, "b",
        AnchorConstraint(lock_position=False, lock_orientation=True),
    )
    after = resolve_anchor(aligned, "b")

    assert (after.x, after.y) == pytest.approx((before.x, before.y))
    assert after.orientation_deg == pytest.approx(90)


def test_required_semantic_tags_must_exist_on_both_anchors():
    first = AnchorAsset("a", (
        _anchor("titik-a", 0, 0, tags=("contact", "grip"), compatibility=("grip",)),
    ))
    second = AnchorAsset("b", (
        _anchor("titik-b", 0, 0, tags=("contact", "support"), compatibility=("grip",)),
    ))
    interaction = AnchorInteraction("filter-tag", (
        AnchorLink("a", "titik-a", "b", "titik-b", required_tags=("grip",)),
    ))

    with pytest.raises(UniversalAnchorError, match="tidak kompatibel"):
        validate_interaction(interaction, {"a": first, "b": second})



def test_scene_registry_resolves_independent_asset_anchors_without_rekayasa_contact(tmp_path):
    """Semua endpoint dimuat dari sidecar dan SceneInstance, bukan objek manual."""
    fixtures = {
        "stickman": [
            ("tangan", 20, 20, "grip", 1, 0),
            ("panggul", 20, 40, "support", 1, 0),
            ("punggung", 20, 30, "support", 1, 0),
            ("belakang-lutut-kiri", 20, 60, "support", 1, 8),
            ("kaki-kiri", 15, 80, "support", None, 0),
            ("kaki-kanan", 25, 80, "support", None, 0),
        ],
        "humanoid": [
            ("tangan", 20, 20, "grip", 1, 0),
            ("panggul", 20, 40, "support", 1, 0),
            ("punggung", 20, 30, "support", 1, 0),
            ("belakang-lutut-kiri", 20, 60, "support", 1, 8),
            ("kaki-kiri", 15, 80, "support", None, 0),
            ("kaki-kanan", 25, 80, "support", None, 0),
        ],
        "cangkir": [
            ("pegangan", 5, 5, "grip", 1, 0),
            ("dasar", 5, 30, "support", 2, 0),
        ],
        "pedang": [("gagang", 5, 5, "grip", 1, 0)],
        "kursi": [
            ("dudukan", 20, 40, "support", 1, 0),
            ("sandaran", 20, 30, "support", 1, 0),
            ("tepi-depan-dudukan", 20, 60, "support", 1, 8),
        ],
        "meja": [("permukaan", 50, 45, "support", 4, 0)],
        "lantai": [
            ("pijakan-kiri", 0, 0, "support", None, 20),
            ("pijakan-kanan", 10, 0, "support", None, 20),
        ],
    }
    project_assets = []
    for asset_id, anchors in fixtures.items():
        source = f"{asset_id}.svg"
        (tmp_path / source).write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="200"></svg>',
            encoding="utf-8",
        )
        sidecar = {
            "asset_id": asset_id,
            "geometry": {
                "width": 100, "height": 200,
                "origin": {"x": 0, "y": 0},
                "pivot": {"x": 0, "y": 0},
            },
            "anchors": [
                {
                    "id": name, "position": {"x": x, "y": y},
                    "tags": ["contact", category],
                    "compatibility": [category],
                    "max_connections": capacity,
                    "radius": radius,
                }
                for name, x, y, category, capacity, radius in anchors
            ],
        }
        (tmp_path / f"{source}.anchors.json").write_text(
            json.dumps(sidecar), encoding="utf-8"
        )
        project_assets.append({
            "id": asset_id, "type": "vector", "source": source,
        })

    registry = AssetRegistry.from_project({"assets": project_assets}, tmp_path)
    scene = Scene.from_dict({
        "id": "uji-anchor-universal", "duration_frames": 1,
        "instances": [
            {"id": "stickman-01", "asset": "stickman", "layer": 0,
             "transform": {"x": 100, "y": 100}},
            {"id": "humanoid-01", "asset": "humanoid", "layer": 1,
             "transform": {"x": 200, "y": 100}},
            {"id": "cangkir-dipegang", "asset": "cangkir", "layer": 2,
             "transform": {"x": 150, "y": 165}},
            {"id": "pedang-dipegang", "asset": "pedang", "layer": 3,
             "transform": {"x": 280, "y": 165}},
            {"id": "kursi-01", "asset": "kursi", "layer": 4,
             "transform": {"x": 300, "y": 250}},
            {"id": "meja-01", "asset": "meja", "layer": 5,
             "transform": {"x": 350, "y": 220}},
            {"id": "lantai-01", "asset": "lantai", "layer": 6,
             "transform": {"x": 400, "y": 350}},
            {"id": "cangkir-kedua", "asset": "cangkir", "layer": 7,
             "transform": {"x": 500, "y": 300, "rotation_deg": 35,
                           "scale_x": 1.4, "scale_y": 0.7}},
        ],
    })
    instances = {
        item.id: anchor_asset_for_instance(registry.get(item.asset_id), item)
        for item in scene.instances
    }

    links = AnchorInteraction("uji-lintas-aset", (
        AnchorLink("stickman-01", "tangan", "cangkir-dipegang", "pegangan"),
        AnchorLink("humanoid-01", "tangan", "pedang-dipegang", "gagang"),
        AnchorLink("humanoid-01", "panggul", "kursi-01", "dudukan"),
        AnchorLink("humanoid-01", "punggung", "kursi-01", "sandaran"),
        AnchorLink("humanoid-01", "belakang-lutut-kiri", "kursi-01", "tepi-depan-dudukan"),
        AnchorLink("humanoid-01", "kaki-kiri", "lantai-01", "pijakan-kiri"),
        AnchorLink("humanoid-01", "kaki-kanan", "lantai-01", "pijakan-kanan"),
        AnchorLink("cangkir-dipegang", "dasar", "meja-01", "permukaan"),
    ))
    # Pemeriksaan metadata/kompatibilitas tidak mengklaim kontak fisik.
    # Posisi setiap instance berasal dari transformasinya sendiri dan sengaja
    # tidak disetel agar semua pasangan menghasilkan jarak nol.
    links_independen = AnchorInteraction("uji-endpoint-independen", tuple(
        AnchorLink(
            link.source_asset_id, link.source_anchor_id,
            link.target_asset_id, link.target_anchor_id,
            constraint=AnchorConstraint(lock_position=False),
        )
        for link in links.links
    ))
    resolved_pairs = validate_interaction(links_independen, instances)

    assert len(resolved_pairs) == 8
    assert any(
        (source.x, source.y) != pytest.approx((target.x, target.y))
        for source, target in resolved_pairs
    )

    # Bila satu pasangan memang perlu dirapatkan, gunakan fungsi alignment engine.
    sebelum = resolve_anchor(instances["cangkir-dipegang"], "pegangan")
    tangan = resolve_anchor(instances["stickman-01"], "tangan")
    assert (sebelum.x, sebelum.y) != pytest.approx((tangan.x, tangan.y))
    cangkir_selaras = align_anchor_assets(
        instances["stickman-01"], "tangan",
        instances["cangkir-dipegang"], "pegangan",
    )
    setelah = resolve_anchor(cangkir_selaras, "pegangan")
    assert (setelah.x, setelah.y) == pytest.approx((tangan.x, tangan.y))
    validasi_kontak = validate_interaction(
        AnchorInteraction("kontak-selaras", (
            AnchorLink("stickman-01", "tangan", "cangkir-dipegang", "pegangan"),
        )),
        {**instances, "cangkir-dipegang": cangkir_selaras},
    )
    assert len(validasi_kontak) == 1

    assert instances["cangkir-dipegang"].id != instances["cangkir-kedua"].id
    assert resolve_anchor(
        instances["cangkir-dipegang"], "pegangan"
    ).x != resolve_anchor(instances["cangkir-kedua"], "pegangan").x


def test_resolved_contact_radius_scales_with_non_uniform_instance_transform():
    asset = AnchorAsset(
        "aset",
        (_anchor("bidang", 0, 0, radius=5),),
        world_matrix=(2, 0, 0, 3, 10, 20),
    )

    resolved = resolve_anchor(asset, "bidang")

    assert resolved.radius == pytest.approx(15)


def test_anchor_metadata_preserves_nested_values_after_resolution():
    definition = AnchorDefinition.from_dict({
        "id": "kait", "x": 1, "y": 2,
        "metadata": {"material": "metal", "limits": {"load": 12}, "active": True},
    })
    asset = AnchorAsset("aset", (definition,))

    resolved = resolve_anchor(asset, "kait")

    assert dict(resolved.metadata)["material"] == "metal"
    assert dict(resolved.metadata)["limits"] == {"load": 12}
    assert dict(resolved.metadata)["active"] is True


def test_character_anchor_adapter_accepts_additional_anatomical_ids():
    from video2d.characters.anchors import resolve_body_anchors

    definition = CharacterDefinition.from_dict({
        "id": "tokoh-anchor-bebas",
        "root_node": "torso",
        "nodes": [{
            "id": "torso",
            "x": 10,
            "y": 20,
            "geometry": {
                "width": 40,
                "height": 80,
                "anchors": {
                    "hand_contact": {"x": 35, "y": 25},
                    "pelvis_support": {"x": 20, "y": 65},
                    "back_surface": {"x": 2, "y": 30},
                    "knee_rear": {"x": 32, "y": 70},
                },
            },
        }],
    })
    rig = CharacterRig(definition)

    resolved = resolve_body_anchors(rig, {
        "hand_contact": ("torso", "hand_contact"),
        "pelvis_support": ("torso", "pelvis_support"),
        "back_surface": ("torso", "back_surface"),
        "knee_rear": ("torso", "knee_rear"),
    })

    assert resolved == {
        "hand_contact": pytest.approx((45, 45)),
        "pelvis_support": pytest.approx((30, 85)),
        "back_surface": pytest.approx((12, 50)),
        "knee_rear": pytest.approx((42, 90)),
    }


def test_character_anchor_adapter_keeps_legacy_aliases_without_requiring_all():
    from video2d.characters.anchors import resolve_body_anchors

    definition = CharacterDefinition.from_dict({
        "id": "tokoh-alias-lama",
        "root_node": "badan",
        "nodes": [{
            "id": "badan",
            "geometry": {
                "width": 20,
                "height": 20,
                "anchors": {"telapak": {"x": 8, "y": 12}},
            },
        }],
    })
    result = resolve_body_anchors(
        CharacterRig(definition),
        {"hand_left": ("badan", "telapak")},
    )

    assert result["hand_left"] == pytest.approx((8, 12))


def test_renderer_and_anchor_adapter_share_identical_instance_matrix(tmp_path):
    from video2d.assets import instance_world_matrix

    source = "benda.svg"
    (tmp_path / source).write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="40"></svg>',
        encoding="utf-8",
    )
    sidecar = {
        "asset_id": "benda",
        "geometry": {
            "width": 80,
            "height": 40,
            "origin": {"x": 7, "y": 9},
            "pivot": {"x": 20, "y": 10},
        },
        "anchors": [{
            "id": "kontak",
            "position": {"x": 30, "y": 12},
            "compatibility": ["contact"],
        }],
    }
    (tmp_path / f"{source}.anchors.json").write_text(
        json.dumps(sidecar), encoding="utf-8"
    )
    registry = AssetRegistry.from_project({
        "assets": [{"id": "benda", "type": "vector", "source": source}],
    }, tmp_path)
    scene = Scene.from_dict({
        "id": "transformasi-benda",
        "duration_frames": 1,
        "instances": [{
            "id": "benda-instance",
            "asset": "benda",
            "layer": 0,
            "transform": {
                "x": 100, "y": 70,
                "rotation_deg": 37,
                "scale_x": 1.7, "scale_y": 0.6,
            },
        }],
    })
    instance = scene.instances[0]
    record = registry.get("benda")

    image_matrix = instance_world_matrix(record, instance, image_size=(80, 40))
    anchor_asset = anchor_asset_for_instance(record, instance)

    assert anchor_asset.world_matrix == pytest.approx(image_matrix)
    # Origin adalah metadata referensi; pivot-lah yang menggeser geometri.
    a, b, c, d, tx, ty = image_matrix
    assert (
        a * 20 + c * 10 + tx,
        b * 20 + d * 10 + ty,
    ) == pytest.approx((100, 70))



def test_multi_node_rig_anchors_use_each_nodes_own_evaluated_world_matrix():
    from video2d.characters import anchor_assets_from_rig

    definition = CharacterDefinition.from_dict({
        "id": "humanoid-multi-node",
        "root_node": "torso",
        "nodes": [
            {
                "id": "torso", "x": 10, "y": 20,
                "geometry": {"width": 20, "height": 20,
                             "anchors": {"pelvis": {"x": 4, "y": 8}}},
            },
            {
                "id": "arm", "parent": "torso", "x": 30, "y": 5,
                "geometry": {"width": 20, "height": 20,
                             "anchors": {"palm": {"x": 6, "y": 2}}},
            },
        ],
    })
    rig = CharacterRig(definition)
    instance = (2, 0, 0, 3, 100, 50)
    assets = anchor_assets_from_rig(
        rig, "hero", instance_matrix=instance
    )

    pelvis = resolve_anchor(assets["hero:torso"], "pelvis")
    palm = resolve_anchor(assets["hero:arm"], "palm")

    # Torso node translation (10,20) + anchor (4,8), then instance scale/translation.
    assert (pelvis.x, pelvis.y) == pytest.approx((128, 134))
    # Arm inherits torso translation plus its own local offset and anchor (6,2).
    assert (palm.x, palm.y) == pytest.approx((192, 131))
    assert assets["hero:torso"].world_matrix != assets["hero:arm"].world_matrix

def test_legacy_character_anchor_adapter_uses_its_own_error_boundary():
    from video2d.characters.anchors import AnchorError, resolve_body_anchors

    definition = CharacterDefinition.from_dict({
        "id": "tokoh-error-adapter",
        "root_node": "badan",
        "nodes": [{
            "id": "badan",
            "geometry": {
                "width": 20,
                "height": 20,
                "anchors": {"telapak": {"x": 8, "y": 12}},
            },
        }],
    })
    rig = CharacterRig(definition)

    with pytest.raises(AnchorError, match="tidak ditemukan"):
        resolve_body_anchors(rig, {"tangan": ("badan", "hilang")})
