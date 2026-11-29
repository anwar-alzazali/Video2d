import random

import pytest

from video2d.motion import Motion, MotionError, MotionEvaluator, interpolate


def _motion():
    return Motion.from_dict({
        "id": "jalan",
        "duration_frames": 21,
        "tracks": [{
            "target_instance": "bola",
            "property": "x",
            "keyframes": [
                {"frame": 0, "value": -10, "interpolation": "linear"},
                {"frame": 10, "value": 20, "interpolation": "ease_in_out"},
                {"frame": 20, "value": 40},
            ],
        }],
    })


@pytest.mark.parametrize("kind", ["step", "linear", "ease_in", "ease_out", "ease_in_out"])
def test_interpolasi_memenuhi_batas(kind):
    assert interpolate(-4, 8, 0, kind) == -4
    assert interpolate(-4, 8, 1, kind) == 8
    assert interpolate(-4, 8, -1, kind) == -4
    assert interpolate(-4, 8, 2, kind) == 8


def test_interpolasi_linear_titik_tengah():
    assert interpolate(-10, 10, 0.5, "linear") == 0


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_interpolasi_menolak_non_finite(bad):
    with pytest.raises(MotionError, match="finite"):
        interpolate(0, 1, bad, "linear")


def test_keyframe_tidak_berurutan_dan_duplikat_ditolak():
    for frames in (
        [{"frame": 5, "value": 1}, {"frame": 2, "value": 2}],
        [{"frame": 2, "value": 1}, {"frame": 2, "value": 2}],
    ):
        with pytest.raises(MotionError, match="berurutan"):
            Motion.from_dict({
                "id": "rusak", "duration_frames": 10,
                "tracks": [{"target_instance": "a", "property": "x", "keyframes": frames}],
            })


def test_keyframe_batas_dan_frame_tidak_berurutan_deterministik():
    evaluator = MotionEvaluator([_motion()])
    expected = evaluator.evaluate(10)
    sequence = [0, 20, 3, 10, 1, 10, 20, 0]
    random.Random(17).shuffle(sequence)
    results = {frame: evaluator.evaluate(frame) for frame in sequence}
    assert results[10] == expected
    assert evaluator.evaluate(0).tracks[0].value == -10
    assert evaluator.evaluate(20).tracks[0].value == 40


def test_data_sumber_tidak_dimutasi():
    motion = _motion()
    before = repr(motion)
    evaluator = MotionEvaluator([motion])
    for frame in (10, 2, 18, 0, 10):
        evaluator.evaluate(frame)
    assert repr(motion) == before


def test_properti_tidak_dikenal_ditolak():
    with pytest.raises(MotionError, match="tidak didukung"):
        Motion.from_dict({
            "id": "salah", "duration_frames": 10,
            "tracks": [{"target_instance": "a", "property": "warna",
                        "keyframes": [{"frame": 0, "value": 1}]}],
        })


def test_skala_opacity_dan_durasi_divalidasi():
    for prop, value in (("scale_x", 0), ("opacity", 1.1)):
        with pytest.raises(MotionError):
            Motion.from_dict({
                "id": "salah", "duration_frames": 10,
                "tracks": [{"target_instance": "a", "property": prop,
                            "keyframes": [{"frame": 0, "value": value}]}],
            })
    with pytest.raises(MotionError, match="duration_frames"):
        Motion.from_dict({
            "id": "salah", "duration_frames": 0,
            "tracks": [{"target_instance": "a", "property": "x",
                        "keyframes": [{"frame": 0, "value": 0}]}],
        })


def test_prioritas_tidak_membiarkan_urutan_track_mengubah_pemenang():
    motions = [
        Motion.from_dict({"id": "rendah", "duration_frames": 10, "tracks": [
            {"target_instance": "a", "property": "x", "priority": 1,
             "keyframes": [{"frame": 0, "value": 10}]}
        ]}),
        Motion.from_dict({"id": "tinggi", "duration_frames": 10, "tracks": [
            {"target_instance": "a", "property": "x", "priority": 2,
             "keyframes": [{"frame": 0, "value": 20}]}
        ]}),
    ]
    assert MotionEvaluator(motions).evaluate(0).by_target()[("a", None)]["x"] == 20
    assert MotionEvaluator(list(reversed(motions))).evaluate(0).by_target()[("a", None)]["x"] == 20


def test_konflik_replace_prioritas_sama_ditolak():
    pertama = _motion()
    kedua = Motion.from_dict({
        "id": "lain", "duration_frames": 21, "tracks": [{
            "target_instance": "bola", "property": "x",
            "keyframes": [{"frame": 0, "value": 3}],
        }],
    })
    with pytest.raises(MotionError, match="Konflik track"):
        MotionEvaluator([pertama, kedua])


def test_keyframe_tunggal_dan_frame_negatif():
    motion = Motion.from_dict({
        "id": "diam", "duration_frames": 5,
        "tracks": [{"target_instance": "a", "property": "x",
                    "keyframes": [{"frame": 2, "value": -7}]}],
    })
    evaluator = MotionEvaluator([motion])
    assert evaluator.evaluate(0).tracks[0].value == -7
    assert evaluator.evaluate(4).tracks[0].value == -7
    with pytest.raises(MotionError, match="non-negatif"):
        evaluator.evaluate(-1)


def test_keyframe_non_finite_ditolak():
    for value in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(MotionError, match="finite"):
            Motion.from_dict({
                "id": "rusak", "duration_frames": 5,
                "tracks": [{"target_instance": "a", "property": "x",
                            "keyframes": [{"frame": 0, "value": value}]}],
            })


def test_track_add_dijumlahkan_setelah_replace():
    motion = Motion.from_dict({
        "id": "komposisi", "duration_frames": 5,
        "tracks": [
            {"target_instance": "a", "property": "x", "priority": 1,
             "blend": "replace", "keyframes": [{"frame": 0, "value": 10}]},
            {"target_instance": "a", "property": "x", "priority": 1,
             "blend": "add", "keyframes": [{"frame": 0, "value": 3}]},
            {"target_instance": "a", "property": "x", "priority": 2,
             "blend": "add", "keyframes": [{"frame": 0, "value": 2}]},
        ],
    })
    result = MotionEvaluator([motion]).evaluate(0).by_target()
    assert result[("a", None)]["x"] == 15


def test_beberapa_instance_dapat_digerakkan_serentak():
    motion = Motion.from_dict({
        "id": "dua-objek", "duration_frames": 5,
        "tracks": [
            {"target_instance": "bola", "property": "x",
             "keyframes": [{"frame": 0, "value": 1}]},
            {"target_instance": "pedang", "property": "rotation_deg",
             "keyframes": [{"frame": 0, "value": 45}]},
        ],
    })
    result = MotionEvaluator([motion]).evaluate(0).by_target()
    assert result[("bola", None)]["x"] == 1
    assert result[("pedang", None)]["rotation_deg"] == 45


def test_rumus_kurva_ease_dan_step_di_titik_tengah():
    assert interpolate(0, 1, 0.5, "step") == 0
    assert interpolate(0, 1, 0.5, "ease_in") == 0.25
    assert interpolate(0, 1, 0.5, "ease_out") == 0.75
    assert interpolate(0, 1, 0.5, "ease_in_out") == 0.5


def test_blend_add_menolak_skala_dan_opacity():
    for prop in ("scale_x", "scale_y", "opacity"):
        with pytest.raises(MotionError, match="blend add"):
            Motion.from_dict({
                "id": "invalid-add", "duration_frames": 5,
                "tracks": [{"target_instance": "a", "property": prop,
                            "blend": "add",
                            "keyframes": [{"frame": 0, "value": 0.1}]}],
            })


def test_komposisi_track_menolak_overflow_non_finite():
    motion = Motion.from_dict({
        "id": "overflow", "duration_frames": 2,
        "tracks": [
            {"target_instance": "a", "property": "x", "blend": "add",
             "keyframes": [{"frame": 0, "value": 1e308}]},
            {"target_instance": "a", "property": "x", "blend": "add",
             "priority": 1, "keyframes": [{"frame": 0, "value": 1e308}]},
        ],
    })
    with pytest.raises(MotionError, match="non-finite"):
        MotionEvaluator([motion]).evaluate(0).by_target()
