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
