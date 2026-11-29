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
