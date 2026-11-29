from video2d.motion import Motion, MotionEvaluator, apply_motion_to_scene
from video2d.scene import Scene


def test_scene_motion_menghasilkan_instance_baru_tanpa_mutasi_sumber():
    scene = Scene.from_dict({
        "id": "adegan", "duration_frames": 11,
        "instances": [{"id": "objek", "asset": "benda", "layer": 0,
                       "transform": {"x": 3, "y": 4, "rotation_deg": 0}}],
    })
    motion = Motion.from_dict({
        "id": "gerak", "duration_frames": 11,
        "tracks": [
            {"target_instance": "objek", "property": "x",
             "keyframes": [{"frame": 0, "value": 3}, {"frame": 10, "value": 30}]},
            {"target_instance": "objek", "property": "rotation_deg",
             "keyframes": [{"frame": 0, "value": 0}, {"frame": 10, "value": 90}]},
        ],
    })
    frame = MotionEvaluator([motion]).evaluate(10)
    moved = apply_motion_to_scene(scene, frame)
    assert scene.instances[0].transform.x == 3
    assert moved.instances[0].transform.x == 30
    assert moved.instances[0].transform.rotation_deg == 90


def test_universal_anchor_mengonsumsi_transformasi_instance_dan_node_teranimasi():
    from video2d.characters import CharacterDefinition, CharacterRig, PoseTransform
    from video2d.characters.anchors import anchor_assets_for_scene_instance
    from video2d.titik_kait import resolve_anchor

    definition = CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": "tokoh", "root_node": "badan",
        "nodes": [{
            "id": "badan", "x": 0, "y": 0,
            "geometry": {"width": 20, "height": 20,
                         "anchors": {"pusat": {"x": 10, "y": 10}}},
        }],
    })
    rig = CharacterRig(definition)
    scene = Scene.from_dict({
        "id": "adegan", "duration_frames": 10,
        "instances": [{"id": "pemeran", "asset": "tokoh", "layer": 0,
                       "transform": {"x": 5, "y": 7}}],
    })
    motion = Motion.from_dict({
        "id": "gerak", "duration_frames": 10,
        "tracks": [{
            "target_instance": "pemeran", "property": "x",
            "keyframes": [{"frame": 0, "value": 5}, {"frame": 9, "value": 15}],
        }],
    })
    frame = MotionEvaluator([motion]).evaluate(9)
    moved_scene = apply_motion_to_scene(scene, frame)
    node_delta = {"badan": PoseTransform(x=3)}
    anchors = anchor_assets_for_scene_instance(
        rig, moved_scene.instances[0], node_transforms=node_delta
    )
    point = resolve_anchor(anchors["pemeran:badan"], "pusat")
    assert (point.x, point.y) == (28, 17)


def test_track_add_menjadi_offset_terhadap_transformasi_dasar_scene():
    scene = Scene.from_dict({
        "id": "adegan", "duration_frames": 5,
        "instances": [{"id": "objek", "asset": "benda", "layer": 0,
                       "transform": {"x": 10, "y": 20, "anchor_x": 0.2}}],
    })
    motion = Motion.from_dict({
        "id": "offset", "duration_frames": 5,
        "tracks": [{"target_instance": "objek", "property": "x", "blend": "add",
                    "keyframes": [{"frame": 0, "value": 7}]}],
    })
    moved = apply_motion_to_scene(scene, MotionEvaluator([motion]).evaluate(0))
    assert moved.instances[0].transform.x == 17
    assert moved.instances[0].transform.anchor_x == 0.2
