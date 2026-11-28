from video2d.scene import Scene, Transform


def test_transform_uses_contract_effective_defaults():
    transform = Transform.from_dict(None)

    assert transform.x == 0
    assert transform.y == 0
    assert transform.scale_x == 1
    assert transform.scale_y == 1
    assert transform.rotation_deg == 0
    assert transform.opacity == 1
    assert transform.anchor_x == 0.5
    assert transform.anchor_y == 0.5


def test_scene_orders_layers_stably():
    scene = Scene.from_dict({
        "id": "adegan",
        "duration_frames": 30,
        "instances": [
            {"id": "depan", "asset": "a", "layer": 5},
            {"id": "belakang", "asset": "b", "layer": 0},
            {"id": "depan-kedua", "asset": "c", "layer": 5},
        ],
    })

    assert [item.id for item in scene.ordered_instances()] == [
        "belakang",
        "depan",
        "depan-kedua",
    ]
    assert [item.id for item in scene.instances] == [
        "depan",
        "belakang",
        "depan-kedua",
    ]



def test_transform_menolak_nan_dan_infinity():
    for nilai in (float("nan"), float("inf"), float("-inf")):
        try:
            Transform.from_dict({"x": nilai})
        except ValueError as error:
            assert "finite" in str(error)
        else:
            raise AssertionError("Transformasi non-finite harus ditolak")


def test_transform_menolak_skala_dan_opacity_di_luar_rentang():
    for nilai in (0, -1):
        try:
            Transform.from_dict({"scale_x": nilai})
        except ValueError as error:
            assert "Skala" in str(error)
        else:
            raise AssertionError("Skala tidak positif harus ditolak")

    try:
        Transform.from_dict({"opacity": 1.1})
    except ValueError as error:
        assert "Opacity" in str(error)
    else:
        raise AssertionError("Opacity di luar rentang harus ditolak")
